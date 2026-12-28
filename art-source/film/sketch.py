"""Draws every shot of The Twelfth Lamp (note 151). Painted so far: the doorstep, the road lamp and the
wide land (art/film/). Everything else is still a rough sketch.

Each shot is a function of (canvas, t, s): t runs 0 to 1 over the shot, s is seconds into it.
"""

import json
import math
import random
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 640, 360
ART = Path(__file__).resolve().parents[2] / "art" / "film"
LAND = json.loads((ART / "land.json").read_text())
WARM = (255, 178, 84)
FONT = "/usr/share/fonts/truetype/ebgaramond/EBGaramond12-Regular.ttf"
SKIN = [(236, 190, 150), (196, 140, 100), (140, 92, 64), (224, 172, 130), (108, 70, 50)]


def mix(a, b, k):
    k = min(1, max(0, k))
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def step(t, a, b):
    """0 before a, 1 after b, smooth between."""
    k = min(1, max(0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


@lru_cache(64)
def halo(r):
    y, x = np.mgrid[-r : r + 1, -r : r + 1]
    k = np.clip(1 - np.hypot(x, y) / r, 0, 1) ** 2
    return (np.round(k * 10) / 10)[..., None]


@lru_cache(32)
def picture(name):
    return Image.open(ART / f"{name}.png").convert("RGBA")


@lru_cache(64)
def cell(name, i, w, h):
    return picture(name).crop((i * w, 0, i * w + w, h))


def see_through(im, k):
    """The picture with its alpha at k, 0 to 1."""
    if k >= 0.995:
        return im
    out = im.copy()
    out.putalpha(im.getchannel("A").point(lambda a: int(a * k)))
    return out


class Canvas:
    def __init__(self):
        self.im = Image.new("RGB", (W, H))
        self.d = ImageDraw.Draw(self.im)

    def sky(self, top, low, to=H):
        self.d.rectangle((0, 0, W, H), fill=low)
        for y in range(0, to, 4):
            self.d.rectangle((0, y, W, y + 3), fill=mix(top, low, y / to))

    def rect(self, x, y, w, h, c):
        if w > 0 and h > 0:
            self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)

    def poly(self, pts, c):
        self.d.polygon(pts, fill=c)

    def oval(self, x, y, rx, ry, c):
        self.d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=c)

    def line(self, pts, c, w=1):
        self.d.line(pts, fill=c, width=w, joint="curve")

    def hill(self, base, amp, wave, phase, c):
        top = [
            (x, base + amp * math.sin(x / wave + phase) + amp * 0.4 * math.sin(x / wave * 2.3 + phase * 3))
            for x in range(0, W + 8, 8)
        ]
        self.poly([(0, H), *top, (W, H)], c)

    def glow(self, x, y, r, k=1.0, c=WARM):
        if k <= 0:
            return
        r, x, y = int(r), int(x), int(y)
        x0, y0, x1, y1 = max(0, x - r), max(0, y - r), min(W, x + r + 1), min(H, y + r + 1)
        if x0 >= x1 or y0 >= y1:
            return
        part = np.asarray(self.im.crop((x0, y0, x1, y1)), float)
        h = halo(r)[y0 - y + r : y1 - y + r, x0 - x + r : x1 - x + r]
        part = np.clip(part + h * k * 0.75 * np.array(c), 0, 255)
        self.im.paste(Image.fromarray(part.astype(np.uint8)), (x0, y0))

    def lay(self, im, x=0, y=0, k=1.0):
        if k > 0:
            im = see_through(im, k)
            self.im.paste(im, (int(x), int(y)), im)

    def fade(self, k, c=(0, 0, 0)):
        if k > 0:
            self.im.paste(Image.blend(self.im, Image.new("RGB", (W, H), c), min(1, k)))

    def text(self, x, y, words, size, c, anchor="mm"):
        self.d.text((x, y), words, font=ImageFont.truetype(FONT, size), fill=c, anchor=anchor)


# ---------------------------------------------------------------- pieces


def stars(c, n=90, seed=1, low=200):
    r = random.Random(seed)
    for _ in range(n):
        c.d.point((r.randrange(W), r.randrange(low)), fill=(150, 160, 190))


def snow(c, s, n=140, seed=2, colour=(214, 224, 236)):
    r = random.Random(seed)
    for _ in range(n):
        x, y, v = r.randrange(W), r.randrange(H), r.uniform(14, 40)
        px = (x + 10 * math.sin(s + x) - s * 9) % W
        c.rect(int(px), int((y + s * v) % H), 2, 2, colour)


def flame(c, x, y, k, s, size=1.0):
    """A flame with its foot at x, y. k is how strong it burns."""
    if k <= 0.02:
        return
    f = 1 + 0.1 * math.sin(s * 11) + 0.06 * math.sin(s * 23)
    h, w = 16 * k * f * size, 5 * math.sqrt(k) * size
    c.poly([(x - w, y - 2), (x + math.sin(s * 7) * size, y - h), (x + w, y - 2), (x, y + 1)], (255, 150, 60))
    c.poly([(x - w / 2, y - 1), (x, y - h * 0.6), (x + w / 2, y - 1)], (255, 232, 160))


def lantern(c, x, y, k, s, size=1.0, reach=90):
    """A road lamp, foot of the glass at x, y."""
    z = size
    c.rect(x - 9 * z, y, 18 * z, 4 * z, (70, 56, 44))
    c.rect(x - 7 * z, y - 24 * z, 14 * z, 24 * z, mix((44, 50, 62), (150, 96, 50), k))
    flame(c, x, y - 3 * z, k, s, z)
    for dx in (-8, 6):
        c.rect(x + dx * z, y - 26 * z, 2 * z, 26 * z, (60, 48, 40))
    c.poly([(x - 11 * z, y - 25 * z), (x, y - 35 * z), (x + 11 * z, y - 25 * z)], (78, 62, 48))
    c.glow(x, y - 10 * z, reach * (0.97 + 0.03 * math.sin(s * 9)), k)


def person(c, x, y, h, coat, kind="human", skin=0, hat=None, back=False, sit=False, sway=0.0, hair=(74, 50, 36), arm=None):
    """A plain figure with its feet at x, y. kind: human, elf, dwarf, brim."""
    wide = {"human": 0.30, "elf": 0.25, "dwarf": 0.48, "brim": 0.44}[kind]
    head = {"human": 0.12, "elf": 0.105, "dwarf": 0.17, "brim": 0.19}[kind] * h
    x += sway
    w, dark = wide * h, mix(coat, (0, 0, 0), 0.3)
    tone = SKIN[skin % 5]
    if not sit:
        c.rect(x - w * 0.32, y - h * 0.14, w * 0.24, h * 0.14, (50, 40, 36))
        c.rect(x + w * 0.08, y - h * 0.14, w * 0.24, h * 0.14, (50, 40, 36))
    top, foot = y - h + head * 1.7, y - (0 if sit else h * 0.1)
    c.poly([(x - w * 0.36, top), (x + w * 0.36, top), (x + w * 0.5, foot), (x - w * 0.5, foot)], coat)
    c.poly([(x + w * 0.1, top), (x + w * 0.36, top), (x + w * 0.5, foot), (x + w * 0.2, foot)], dark)
    if arm:
        c.line([(x + w * 0.3 * (1 if arm[0] > x else -1), top + h * 0.08), arm], dark, max(2, int(h * 0.07)))
        c.oval(*arm, h * 0.04, h * 0.04, tone)
    hy = y - h + head
    if kind in ("elf", "brim"):
        e = head * (1.9 if kind == "brim" else 1.5)
        for side in (-1, 1):
            c.poly([(x, hy + head * 0.3), (x + side * e, hy - head * 0.4), (x, hy - head * 0.3)], tone)
    c.oval(x, hy, head, head, hair if back else tone)
    if not back:
        c.d.pieslice((x - head, hy - head, x + head, hy + head), 180, 360, fill=hair)
        if h > 60:
            for side in (-0.4, 0.4):
                c.rect(x + side * head - 1, hy + head * 0.15, 2, 2, (40, 28, 26))
    if kind == "dwarf" and not back:
        c.poly([(x - head * 0.9, hy + head * 0.3), (x + head * 0.9, hy + head * 0.3), (x, hy + head * 2.4)], (170, 96, 52))
    if hat:
        c.rect(x - head * 1.5, hy - head * 0.7, head * 3, max(2, head * 0.3), mix(hat, (0, 0, 0), 0.25))
        c.rect(x - head * 0.8, hy - head * 1.6, head * 1.6, head, hat)


FOLK = [
    dict(coat=(80, 110, 84), kind="elf", skin=2, hair=(40, 32, 34)),
    dict(coat=(150, 84, 56), kind="dwarf", skin=0),
    dict(coat=(84, 96, 140), kind="human", skin=1),
    dict(coat=(176, 128, 62), kind="brim", skin=0, hat=(140, 60, 56)),
    dict(coat=(120, 88, 132), kind="elf", skin=0, hair=(206, 188, 140)),
    dict(coat=(110, 116, 70), kind="brim", skin=3, hat=(70, 96, 120)),
    dict(coat=(132, 72, 72), kind="human", skin=4, hair=(30, 24, 26)),
    dict(coat=(92, 82, 74), kind="dwarf", skin=3),
]
TALL = {"human": 1.0, "elf": 1.1, "dwarf": 0.7, "brim": 0.62}


def folk(c, i, x, y, h, **more):
    look = {**FOLK[i % len(FOLK)], **more}
    person(c, x, y, h * TALL[look["kind"]], **look)


def house(c, x, y, z, lit=0.0, wall=(112, 92, 76), roof=(74, 54, 48), white=0.0):
    """A small road house, middle of its foot at x, y; z is half its width."""
    c.rect(x - z, y - z, 2 * z, z, wall)
    c.poly([(x - z * 1.2, y - z), (x, y - z * 1.9), (x + z * 1.2, y - z)], mix(roof, (220, 228, 238), white))
    pane = mix((34, 36, 48), (255, 204, 116), lit)
    for dx in (-0.68, 0.38):
        c.rect(x + dx * z, y - z * 0.7, z * 0.3, z * 0.3, pane)
    c.rect(x - z * 0.16, y - z * 0.6, z * 0.34, z * 0.6, (52, 38, 32))


def tree(c, x, y, z, leaf, trunk=(66, 48, 40)):
    c.rect(x - z * 0.1, y - z * 0.6, z * 0.2, z * 0.6, trunk)
    for dx, dy, r in ((-0.3, 0.8, 0.36), (0.3, 0.82, 0.34), (0, 1.12, 0.42)):
        c.oval(x + dx * z, y - dy * z, r * z, r * z, mix(leaf, (255, 255, 255), 0.06 * dy))


def table(c, x0, x1, y, cloth=(150, 104, 66)):
    c.rect(x0, y, x1 - x0, 12, cloth)
    c.rect(x0, y + 12, x1 - x0, 5, mix(cloth, (0, 0, 0), 0.35))
    for x in range(x0 + 14, x1, 110):
        c.rect(x, y + 17, 8, 60, mix(cloth, (0, 0, 0), 0.45))


def plate(c, x, y, z=1.0):
    c.oval(x, y, 13 * z, 4 * z, (222, 214, 198))
    c.oval(x, y - 1, 8 * z, 2 * z, (190, 178, 160))


def room(c, wall=(92, 70, 54), floor=(74, 54, 42), line=250):
    c.rect(0, 0, W, line, wall)
    for x in range(40, W, 140):
        c.rect(x, 0, 12, line, mix(wall, (0, 0, 0), 0.3))
    c.rect(0, 26, W, 12, mix(wall, (0, 0, 0), 0.35))
    c.rect(0, line, W, H - line, floor)
    for y in range(line + 16, H, 24):
        c.rect(0, y, W, 2, mix(floor, (0, 0, 0), 0.25))


# ---------------------------------------------------------------- the road from above

# House 1, Highsill, is in the far east (right); house 12, the valley, in the west (left). The other ten lie
# spread over the land between them, on roads that branch and meet (owner, 2026-12-28): never in a row.
# art/film/land.json holds where everything stands.


def road(c, burn, s, white=0.0, city=None):
    """The painted land. burn: how strong each lamp is; city: None or an overlay's name."""
    c.lay(picture("land"))
    c.lay(picture("land-snow"), k=white)
    if city:
        c.lay(picture(city))
    for i, house_ in enumerate(LAND["houses"]):
        x, y = house_["lamp"]
        light = picture("land-light-city") if city and i == 0 else cell("land-lights", i, 96, 96)
        c.lay(light, x - 48, y - 48, burn[i] * (0.95 + 0.05 * math.sin(s * 6 + i * 2)))


# ---------------------------------------------------------------- part 1


def doorsill(c, t, s, burn=None):
    k = step(s, 1.4, 2.4) if burn is None else burn
    c.lay(picture("doorsill"))
    c.lay(picture("doorsill-lit"), k=k * (0.95 + 0.05 * math.sin(s * 9)))
    c.lay(cell("road-lamp", 0, 48, 80), 368, 233)
    c.lay(cell("road-lamp", 1 + (0, 1, 2, 1, 0, 2)[int(s * 6) % 6], 48, 80), 368, 233, min(1, k * 1.4))


KITCHEN = json.loads((ART / "kitchen.json").read_text())


def kitchen(c, t, s):
    c.lay(picture("kitchen"))
    k = KITCHEN["fire"]
    c.lay(cell("kitchen-fire", (0, 1, 2, 1)[int(s * 6) % 4], *k["cell"]), k["x"], k["y"])
    k = KITCHEN["arm"]
    c.lay(cell("kitchen-arm", int(s * 1.4) % 2, *k["cell"]), k["x"], k["y"])
    # every sleeper breathes at a pace of their own
    k = KITCHEN["breath"]
    for i, place in enumerate(k["places"]):
        if math.sin(s * (1.5 + 0.13 * (i * 5 % 4)) + i * 2.3) > 0:
            c.lay(cell("kitchen-breath", place["cell"], *k["cell"]), place["x"], place["y"])


def lamps_west(c, t, s):
    road(c, [step(t, 0.18 + i * 0.063, 0.22 + i * 0.063) for i in range(12)], s)


def hall(c, s, people=True, dim=0.0, empty=(), count=9, y=250):
    room(c, (104, 78, 56), (80, 58, 44), 270)
    for x in (150, 460):
        c.rect(x, 70, 50, 60, (44, 56, 88))
    if people:
        for i in range(count):
            if i not in empty:
                folk(c, i, 60 + i * 520 / (count - 1), y + 30, 150, sit=True, sway=2 * math.sin(s * 1.3 + i * 1.7))
    table(c, 20, 620, y)
    for i in range(count):
        plate(c, 60 + i * 520 / (count - 1), y - 1)
    for x in (120, 320, 520):
        c.rect(x - 2, y - 18, 5, 16, (232, 222, 196))
        flame(c, x, y - 18, 0.7, s + x, 0.8)
        c.glow(x, y - 26, 130, 0.45 * (1 - dim))


SHARES = json.loads((ART / "four-shares.json").read_text())
PLATE = json.loads((ART / "extra-plate.json").read_text())
NAMED = (("elves", 3.9), ("dwarves", 6.6), ("humans", 9.2), ("brimmers", 12.0))  # when the narrator names each


GLEAM = 0.55  # how far a named people is lifted toward its lit look; at 1 skin and cloth change color


def table_move(name, s):
    """Which cell each small movement at the long table shows at s seconds."""
    if name == "stream":
        return int(s * 8) % 3
    if name == "mug":
        return int(s % 5 > 3.2)
    if name == "blink":
        return int(s % 3.7 > 3.55)
    if name == "tear":
        return min(2, int(max(0, s - 9.4) * 3))
    start = {"nod": 6.9, "turn": 2.2, "weight": 11.6}[name]
    beat = int(((s - start) % 5.5) * 3)
    return (0, 1, 2, 1, 0)[beat] if s >= start and beat < 5 else 0


def four_shares(c, t, s):
    moves = SHARES["moves"]
    moves = moves.items() if isinstance(moves, dict) else [(m["file"][:-4].split("-")[-1], m) for m in moves]

    def small(row, group=None, k=1.0):
        for _, m in moves:
            if group in (None, m["group"]):
                w, h = m["cell"]
                x = table_move(m["file"][:-4].split("-")[-1], s) * w
                c.lay(picture(m["file"][:-4]).crop((x, row * h, x + w, row * h + h)), m["x"], m["y"], k)

    c.lay(picture("four-shares"))
    small(0)
    for i, (who, at) in enumerate(NAMED):
        until = NAMED[i + 1][1] if i < 3 else 16.4
        k = step(s, at - 0.3, at + 0.4) * (1 - step(s, until - 0.3, until + 0.4))
        if k > 0:
            c.fade(0.22 * k, (14, 10, 22))
            c.lay(picture(f"four-shares-{who}"), k=GLEAM * k)
            small(1, who, GLEAM * k)
    w, h = SHARES["candles"]["cell"]
    for place in SHARES["candles"]["places"]:
        row = place["row"]
        x = (int(s * 6) + row) % 3 * w
        c.lay(picture("four-shares-candles").crop((x, row * h, x + w, row * h + h)), place["x"], place["y"])


def extra_plate(c, t, s):
    def between(k, a, b):
        return round(a[0] + (b[0] - a[0]) * k), round(a[1] + (b[1] - a[1]) * k)

    c.lay(picture("extra-plate"))
    hand, shade = PLATE["hand"], PLATE["shade"]
    down, away = step(s, 0.7, 2.3), step(s, 3.0, 4.3)
    size = hand["cell"]
    if down < 1:
        # from beyond the edge of the picture to the table; the shade keeps under the plate and closes up as it lands
        x, y = between(down, (-300, 226), hand["end"])
        high = 1 - down
        dx, dy = shade["end"][0] - hand["end"][0], shade["end"][1] - hand["end"][1]
        c.lay(cell("extra-plate-shade", 0, *size), x + dx + round(10 * high), y + dy + round(9 * high), k=0.45 + 0.55 * down)
        c.lay(cell("extra-plate-hand", 0, *size), x, y)
    elif away == 0:
        c.lay(cell("extra-plate-set", 0, *size), PLATE["set"]["x"], PLATE["set"]["y"])
    else:
        c.lay(cell("extra-plate-set", 1, *size), PLATE["set"]["x"], PLATE["set"]["y"])
        c.lay(cell("extra-plate-hand", 1, *size), *between(away, hand["end"], (-300, 232)))
    k = PLATE["candle"]
    c.lay(cell("extra-plate-candle", int(s * 6) % 3, *k["cell"]), k["places"][0]["x"], k["places"][0]["y"])


# ---------------------------------------------------------------- part 2


COLD = json.loads((ART / "first-out-hands.json").read_text())


def first_out(c, t, s):
    k = 1 - step(s, 0.8, 2.4)
    if s < 4.2:
        doorsill(c, t, s, k * (0.85 + 0.15 * math.sin(s * 17)))
        for i in range(5):
            if s > 2.2:
                c.rect(int(391 + 4 * math.sin(s * 2 + i)), int(238 - (s - 2.2) * 18 - i * 6), 2, 2, (74, 78, 108))
        c.fade(step(s, 3.95, 4.2))
        return
    s -= 4.2
    c.lay(picture("first-out-hands"))
    tilt = COLD["tilt"]
    n = int(s * tilt["fps"])
    pose = tilt["order"][n] if n < len(tilt["order"]) else tilt["order"][-1]
    c.lay(cell("first-out-hands-tilt", pose, *tilt["cell"]), tilt["x"], tilt["y"])
    # into the lamp, a blink, and after a second blink out to the road
    face = 1 if 1.7 <= s < 1.85 or 4.1 <= s < 4.25 else 2 if s >= 4.25 else 0
    k = COLD["face"]
    c.lay(cell("first-out-hands-face", face, *k["cell"]), k["x"], k["y"])
    k = COLD["smoke"]
    part_of(c, "first-out-hands-smoke", int(s * k["fps"]) % 4, pose, *k["cell"], k["x"], k["y"])
    c.fade(1 - step(s, 0, 0.3))


def lamps_fail(c, t, s):
    burn = [1 - step(t, 0.08 + i * 0.07, 0.13 + i * 0.07) for i in range(11)] + [1]
    road(c, burn, s, white=step(t, 0.1, 0.9))


def empty_road(c, t, s):
    c.lay(picture("empty-road"))
    snow(c, s, 110, colour=(150, 164, 200))
    # the far light burns on top of the snow: it must never get lost
    c.lay(cell("empty-road-light", int(s * 3) % 2, 72, 48), 40, 172)


DOOR = json.loads((ART / "back-door.json").read_text())
PLATES = json.loads((ART / "plates.json").read_text())
INSIDE = 6.5  # seconds in, when the picture goes from the yard to the washing up


def back_door(c, t, s):
    if s < INSIDE:
        c.lay(picture("back-door"))
        k = DOOR["knock"]
        # two knocks of three raps
        n = min(int((s - 0.5) * k["fps"]), 6) if 0.5 <= s < 1.7 else min(int((s - 1.8) * k["fps"]), 6) if s >= 1.8 else 0
        c.lay(cell("back-door-knock", k["order"][max(0, n)], *k["cell"]), k["x"], k["y"])
        c.lay(picture("back-door-open"), k=step(s, 4.2, 4.7))
        snow(c, s, 130, colour=(176, 188, 216))
        c.fade(step(s, INSIDE - 0.3, INSIDE))
        return
    c.lay(picture("plates"))
    k = PLATES["people"]
    w, h = k["cell"]
    for i, who in enumerate(k["places"]):
        n = k["order"][int(s * k["fps"] + i * 2) % 4] * w
        c.lay(picture("plates-people").crop((n, who["row"] * h, n + who["w"], who["row"] * h + who["h"])), who["x"], who["y"])
    k = PLATES["stack"]
    c.lay(cell("plates-stack", min(3, int((s - INSIDE) / 0.9)), *k["cell"]), k["x"], k["y"])
    k = PLATES["steam"]
    c.lay(cell("plates-steam", int(s * k["fps"]) % 3, *k["cell"]), k["x"], k["y"])
    c.fade(1 - step(s, INSIDE, INSIDE + 0.3))


def bridge(c, y, upto=1.0, stone=(128, 126, 134), numbers=0.0):
    """The three-arched bridge, x 90 to 550, road at y. upto: share of its stones in place."""
    r = random.Random(9)
    cells = []
    for row in range(6):
        for col in range(23):
            x = 90 + col * 20 + (row % 2) * 10
            arch = min(abs(x + 10 - a) for a in (170, 320, 470))
            if (arch / 58) ** 2 + ((5.5 - row) / 4.4) ** 2 < 1:
                continue
            cells.append((x, y + row * 13, r.uniform(-14, 14)))
    cells.sort(key=lambda q: -q[1] * 10 + abs(q[0] - 320) * -0.6)
    for n, (x, yy, shade) in enumerate(cells):
        if n < upto * len(cells):
            c.rect(x, yy, 19, 12, tuple(int(v + shade) for v in stone))
            if numbers and n % 3 == 0:
                c.text(x + 10, yy + 6, str(n + 1), 10, mix(stone, (250, 250, 240), numbers))


def valley_river(c, sky, land, water, s):
    c.sky(*sky, 170)
    c.hill(150, 16, 70, 1, mix(land, sky[1], 0.5))
    c.rect(0, 176, W, H, land)
    c.poly([(150, 360), (110, 262), (200, 176), (440, 176), (530, 262), (490, 360)], water)
    for i in range(12):
        x = 170 + (i * 67) % 290
        c.rect(x + 6 * math.sin(s + i), 270 + i * 7, 26, 2, mix(water, (255, 255, 255), 0.25))


BRIDGE = json.loads((ART / "bridge.json").read_text())


def painted_bridge(c, light, n, s, people=None):
    """The painted river with the first n stones of the bridge; dawn is always whole. people(c) draws on the deck."""
    c.lay(picture(f"bridge-{light}"))
    row = BRIDGE["water"]["rows"].index(light)
    water = picture("bridge-water").crop((int(s * 2.5) % 3 * W, row * H, int(s * 2.5) % 3 * W + W, row * H + H))
    if light != "dawn":
        stack = max(i for i, k in enumerate(BRIDGE["stack"]["from_pieces"]) if int(n) >= k)
        c.lay(cell(f"bridge-stack-{light}", stack, *BRIDGE["stack"]["cell"]), *BRIDGE["stack"]["at"])
        # each shade fades in over two stones so the water never jumps
        shades = BRIDGE["shade"]["from_pieces"]
        for i, k in enumerate(shades):
            if n >= k and (i + 1 == len(shades) or n < shades[i + 1] + 2):
                c.lay(cell(f"bridge-shade-{light}", i, W, H), k=1.0 if i == 0 or n >= k + 2 else (n - k) / 2)
    c.lay(water)
    if light != "dawn":
        stones = picture(f"bridge-stones-{light}")
        for piece in BRIDGE["pieces"]["list"][: int(n)]:
            x, y, w, h = piece["cell"]
            c.lay(stones.crop((x, y, x + w, y + h)), *piece["at"])
    if people:
        people(c)
    if light == "dawn" or n >= len(BRIDGE["pieces"]["list"]):
        c.lay(picture(f"bridge-front-{light}"))


CROWD = json.loads((ART / "bridge-people.json").read_text())


def someone(c, shot, who, frame, at=None):
    x, y, w, h = who["cell"]
    c.lay(picture(CROWD[shot]["file"][:-4]).crop((x + frame * w, y, x + frame * w + w, y + h)), *(at or who["paste"]))


def bank(c, shot, s, skip=()):
    for who in CROWD[shot]["people"]:
        if who["layer"] == "bank" and who["name"] not in skip:
            order = who["order"]
            someone(c, shot, who, order[(int(s * who["fps"]) + who.get("start", 0)) % len(order)])


def goodbye(c, t, s):
    queen = CROWD["goodbye"]["people"][0]
    lane = BRIDGE["deck"]["far_lane"]

    def walk(c):
        pace = int(s * queen["fps"])
        x = 215 + pace * queen["step"]
        y = np.interp(x, [q[0] for q in lane], [q[1] for q in lane])
        someone(c, "goodbye", queen, pace % queen["cells"], (round(x) - queen["feet"][0], round(y) - queen["feet"][1]))

    painted_bridge(c, "dawn", 34, s, walk)
    bank(c, "goodbye", s)
    snow(c, s, 26, colour=(120, 130, 172))


def bridge_down(c, t, s):
    painted_bridge(c, "frost", 29 - 20 * step(t, 0.08, 0.95), s)
    who = {q["name"]: q for q in CROWD["down"]["people"]}
    bank(c, "down", s, ("carrier", "breath-carrier", "chalker"))
    someone(c, "down", who["chalker"], who["chalker"]["order"][min(9, int(s * 2))])
    # he carries his stone down once, sets it by the pile and stays
    man, pace = who["carrier"], int(s * 6)
    n = min(pace, 21)
    frame = n % 4 if pace < 22 else 4 if pace < 26 else 5
    x, y = (136 - n, 254 + 3 * n) if pace < 22 else (114, 320)
    someone(c, "down", man, frame, (x - man["feet"][0], y - man["feet"][1]))


@lru_cache(2)
def map_ink():
    return np.asarray(picture("forgotten-ink")), np.asarray(picture("forgotten-when").convert("L")) / 255


def forgotten(c, t, s):
    c.lay(picture("forgotten"))
    ink, when = map_ink()
    # the ink goes pixel by pixel; each leaves a pale mark for a moment
    left = (when - step(t, 0.1, 0.98) * 0.5 - 0.5 * min(1, max(0, (t - 0.1) / 0.75))) / 0.07
    px = ink.copy()
    px[..., 3] = np.where(left > 0, 255, np.clip(1 + left, 0, 1) * 90) * (ink[..., 3] > 0)
    c.lay(Image.fromarray(px))


# ---------------------------------------------------------------- part 3

SEASONS = [
    ((150, 196, 220), (206, 226, 214), (110, 160, 84), (132, 184, 96)),
    ((120, 184, 226), (222, 230, 200), (84, 142, 70), (70, 128, 66)),
    ((196, 176, 170), (240, 210, 160), (150, 128, 70), (204, 116, 52)),
    ((150, 168, 198), (214, 220, 230), (208, 218, 230), (150, 160, 176)),
]


NOTCHES = json.loads((ART / "notches.json").read_text())


def notches(c, t, s):
    # the seasons go round twice, each fading into the next, and end on spring
    k = min(8, t * 10)
    i, part = int(k), k - int(k)
    names = ("spring", "summer", "fall", "winter")
    c.lay(picture(f"notches-{names[i % 4]}"))
    c.lay(picture(f"notches-{names[(i + 1) % 4]}"), k=step(part, 0.55, 1.0) if i < 8 else 0)
    cuts, hand = NOTCHES["cuts"], NOTCHES["hand"]
    w, h = cuts["cell"]
    # a line climbs the post, and the newer cuts show only below it
    line = np.interp(t, (0, 0.8), (cuts["tops"][0], cuts["tops"][-1])) - cuts["y"]
    n = min(4, sum(line + cuts["y"] < top for top in cuts["tops"]))
    c.lay(cell("notches-cuts", max(0, n - 1), w, h), cuts["x"], cuts["y"])
    if n:
        low = int(line)
        c.lay(cell("notches-cuts", n, w, h).crop((0, low, w, h)), cuts["x"], cuts["y"] + low)
    come = step(t, 0.78, 0.88)
    if come > 0:
        w, h = hand["cell"]
        at = hand["order"][int(s * hand["fps"]) % 4] if come == 1 else 0
        c.lay(cell("notches-hand", at, w, h), hand["x"] - 260 * (1 - come), hand["y"] + 60 * (1 - come))


def farmer(c, x, y, h, **more):
    person(c, x, y, h, (72, 104, 136), hair=(96, 60, 40), back=True, hat=(196, 160, 92), **more)


FIRST = json.loads((ART / "arrival.json").read_text())
YEAR = json.loads((ART / "farm-year.json").read_text())
HALL = json.loads((ART / "hall-mended.json").read_text())


def arrival(c, t, s):
    c.lay(picture("arrival"))
    k = FIRST["cart"]
    pace = max(0, int((s - 0.8) * k["fps"]))
    c.lay(cell("arrival-cart", pace % k["frames"], *k["cell"]), max(k["end"][0], k["at"][0] - pace * k["step"]), k["at"][1])
    k = FIRST["farmer"]
    c.lay(cell("arrival-farmer", k["order"][int(s * k["fps"]) % len(k["order"])], *k["cell"]), *k["at"])


def farm_year(c, t, s):
    seasons = ("spring", "summer", "fall", "winter")
    each = 9.6 / 4
    for i, name in enumerate(seasons):
        k = 1.0 if i == 0 else step(s, i * each - 0.35, i * each + 0.35)
        if k == 0 or s > (i + 1) * each + 0.36:
            continue
        c.lay(picture(f"farm-year-{name}"), k=k)
        for bit in YEAR["bits"]["list"]:
            if bit["season"] == name:
                x, y, w, h = bit["box"]
                x += int(s * bit["fps"]) % bit["frames"] * w
                c.lay(picture("farm-year-bits").crop((x, y, x + w, y + h)), *bit["at"], k)
        who = YEAR["farmer"]["rows"][i]
        pace = max(0, int((s - i * each) * who["fps"]))
        x, y = who["paste"]
        if "path" in who:
            (x0, y0), (x1, y1) = who["path"]
            q = min(1, pace * who["step"] / max(abs(x1 - x0), 1))
            x, y = x + round((x1 - x0) * q), y + round((y1 - y0) * q)
        w, h = YEAR["farmer"]["cell"]
        n = who["order"][pace % len(who["order"])] * w
        c.lay(picture("farm-year-farmer").crop((n, i * h, n + w, i * h + h)), x, y, k)
        if name == "winter":
            fall = Canvas()
            fall.im.paste(c.im)
            snow(fall, s, 110, colour=(236, 242, 250))
            c.im.paste(Image.blend(c.im, fall.im, k))


def hall_mended(c, t, s):
    c.lay(picture("hall-mended-old"))
    at = {"roof": 1.3, "windows": 2.5, "door": 3.6}
    for name, start in at.items():
        c.lay(picture(f"hall-mended-{name}"), k=step(s, start, start + 0.6))
    k = HALL["smoke"]
    c.lay(cell("hall-mended-smoke", int(s * k["fps"]) % k["frames"], *k["cell"]), *k["at"], step(s, 3.6, 4.4))
    for who in HALL["people"]["list"]:
        gone = step(s, at[who["until"]] + 0.4, at[who["until"]] + 0.8) if "until" in who else 0
        x, y, w, h = who["cell"]
        x += who["order"][int(s * who["fps"]) % len(who["order"])] * w
        c.lay(picture("hall-mended-people").crop((x, y, x + w, y + h)), *who["paste"], 1 - gone)


def bridge_back(c, t, s):
    done = 0.72
    painted_bridge(c, "spring", 34 * min(1, step(t, 0.04, done) + (t >= done)), s)
    landed = s - done * s / max(t, 0.001)  # seconds since the last stone
    for who in CROWD["back"]["people"]:
        glad = landed - who["glad_after"] if t >= done else -1
        beat = glad * (2.6 + who["glad_after"])
        someone(c, "back", who, 0 if glad < 0 else 1 if beat < 0.4 else 2 - int(beat - 0.4) % 2)


# ---------------------------------------------------------------- part 4


GLADE = json.loads((ART / "evenglade.json").read_text())
SUPPER = json.loads((ART / "supper.json").read_text())


def part_of(c, name, col, row, w, h, x, y):
    """One cell of a strip that has several rows."""
    c.lay(picture(name).crop((col * w, row * h, col * w + w, row * h + h)), x, y)


def evenglade(c, t, s):
    c.lay(picture("evenglade"))
    # one after another the doors go dark
    out = [step(s, at, at + 0.7) for at in (2.6, 5.0, 7.2)]
    for i, k in enumerate(out):
        c.lay(cell("evenglade-doors", i, W, H), k=k)
    k = GLADE["people"]
    for i, who in enumerate(k["places"]):
        dark = sum(q > 0.5 for q in out)
        part_of(c, "evenglade-people", dark * 3 + (0, 1, 2, 1)[int(s / 1.1 + i * 0.7) % 4], who["row"], *k["cell"], who["x"], who["y"])
    k = GLADE["lantern"]
    c.lay(cell("evenglade-lantern", (0, 1, 2, 1)[int(s * 1.6) % 4], *k["cell"]), k["x"], k["y"])
    k = GLADE["leaves"]
    w, h = k["cell"]
    for i, fall in enumerate(k["falls"]):
        q = (s + 3 - fall["start"]) / fall["seconds"]
        if 0 < q < 1:
            (x0, y0), (x1, y1) = fall["from"], fall["to"]
            x = x0 + (x1 - x0) * q + fall["sway"] * math.sin(q * 14 + i)
            part_of(c, "evenglade-leaves", int(s * 3 + i) % 4, i % k["rows"], w, h, round(x), round(y0 + (y1 - y0) * q))


def supper(c, t, s):
    c.lay(picture("supper"))
    k = SUPPER["fire"]
    for i, place in enumerate(k["places"]):
        part_of(c, "supper-fire", int(s * 6 + i * 1.7) % 3, place["row"], *k["cell"], place["x"], place["y"])
    k = SUPPER["people"]
    oriel, elf, cup = k["places"]
    dish = int(s > 1.1)
    part_of(c, "supper-people", dish, 0, *k["cell"], oriel["x"], oriel["y"])
    part_of(c, "supper-people", 2 * dish + int(s * 2.2) % 2, 1, *k["cell"], elf["x"], elf["y"])
    part_of(c, "supper-people", 2 * dish + int(1.9 < s < 3.4), 2, *k["cell"], cup["x"], cup["y"])


WELL, LAMPS, HORSE = (json.loads((ART / f"three-shares-{n}.json").read_text()) for n in ("well", "lamps", "horse"))
PANELS = (3.55, 7.6)  # seconds in, when the lamp crew and then the horse take over


def well(c, s):
    c.lay(picture("three-shares-well"))
    for name in ("haul", "scrub", "water", "drops"):
        k = WELL[name]
        n = int((s - k.get("start", 0)) * k["fps"])
        if n >= 0:
            n = min(n, k["cells"] - 1) if name == "haul" else n % k["cells"]
            c.lay(cell(f"three-shares-well-{name}", n, *k["cell"]), k["x"], k["y"])


def lamp_crew(c, s):
    c.lay(picture("three-shares-lamps"))
    k = LAMPS["light"]
    burn = [step(s, at, at + k["fade"]) for at in k["starts"]]
    for i, on in enumerate(burn):
        c.lay(cell("three-shares-lamps-light", i, W, H), k=on)
    lit = sum(on > 0.5 for on in burn)
    k = LAMPS["hands"]
    for i, who in enumerate(k["places"]):
        order = k["order"][i]
        part_of(c, "three-shares-lamps-hands", lit * 3 + order[int(s * k["fps"][i]) % len(order)], i, *k["cell"], who["x"], who["y"])
    k = LAMPS["flame"]
    for i, place in enumerate(k["places"]):
        c.lay(cell("three-shares-lamps-flame", k["order"][(int(s * k["fps"]) + i * 2) % 6], *k["cell"]), place["x"], place["y"], burn[i])


def saddled(c, s):
    c.lay(picture("three-shares-horse"))
    k = HORSE["fire"]
    c.lay(cell("three-shares-horse-fire", k["order"][int(s * k["fps"]) % 4], *k["cell"]), k["x"], k["y"])
    k = HORSE["walk"]
    pace = int(s * 8)
    c.lay(cell("three-shares-horse-walk", pace % k["cells"], *k["cell"]), -96 + pace * k["step"], k["y"])
    k = HORSE["grass"]
    c.lay(cell("three-shares-horse-grass", int(s * k["fps"]) % 4, *k["cell"]), k["x"], k["y"])


def three_shares(c, t, s):
    first, second = PANELS
    if s < first:
        well(c, s)
    elif s < second:
        lamp_crew(c, s - first)
    else:
        saddled(c, s - second)
    for cut in PANELS:
        c.fade(1 - min(1, abs(s - cut) / 0.25))


def crossroads(c, t, s):
    c.sky((46, 50, 92), (190, 140, 130), 200)
    c.rect(0, 196, W, H, (96, 104, 74))
    c.poly([(0, 270), (640, 246), (640, 290), (0, 320)], (156, 128, 96))
    c.poly([(290, 196), (340, 196), (420, 360), (240, 360)], (156, 128, 96))
    k = step(t, 0.1, 0.75)
    house(c, 480, 236, 52, step(t, 0.55, 0.7))
    for i, (x, colour) in enumerate(((70, (170, 74, 62)), (160, (84, 120, 140)), (250, (206, 192, 166)), (590, (120, 140, 80)))):
        if k > i * 0.2:
            c.rect(x - 34, 208, 68, 34, mix(colour, (0, 0, 0), 0.3))
            c.poly([(x - 42, 210), (x, 178), (x + 42, 210)], colour)
    for i in range(14):
        if k > i / 14:
            folk(c, i, 40 + (i * 131) % 570, 280 + (i * 37) % 70, 84, sway=2 * math.sin(s * 3 + i))
    on = step(t, 0.55, 0.65)
    c.rect(398, 206, 5, 50, (60, 46, 40))
    lantern(c, 400, 208, on, s, 1.1, 130)
    farmer(c, 372, 276, 100, arm=(392, 204 + 30 * (1 - step(t, 0.3, 0.5))))
    c.glow(392, 204 + 30 * (1 - step(t, 0.3, 0.5)), 22, 1 - on)


# ---------------------------------------------------------------- part 5


def the_war(c, t, s):
    if t < 0.70:
        c.sky((70, 74, 88), (160, 140, 132), 230)
        for i in range(4):
            for j in range(9):
                c.oval(90 + i * 150 + j * 5 + 4 * math.sin(s + j), 170 - j * 14, 6 + j * 1.6, 6 + j, (104, 100, 106))
        c.hill(196, 12, 70, 2, (92, 90, 94))
        c.rect(0, 220, W, 90, (112, 108, 112))
        for x in range(0, W, 40):
            c.rect(x, 208, 24, 14, (112, 108, 112))
        c.rect(0, 306, W, 54, (92, 86, 80))
        for i in range(6):
            x = 60 + i * 104
            folk(c, (2, 6, 2, 6, 6, 2)[i], x, 330, 110, coat=(96 + i % 2 * 14, 92, 98), sit=True, sway=1.5 * math.sin(s + i))
            c.line([(x + 30, 330), (x + 38, 214)], (74, 60, 50), 4)
            c.rect(x - 14, 290, 28, 5, (204, 196, 184))
        return
    room(c, (74, 72, 82), (58, 54, 62), 270)
    c.rect(270, 60, 90, 90, (128, 132, 150))
    for i in range(7):
        x = 66 + i * 84
        if i in (1, 5):
            folk(c, 2 + 4 * (i == 5), x, 280, 150, sit=True, coat=(96, 92, 104))
        else:
            for dx in (-22, 16):
                c.rect(x + dx, 172, 7, 90, (82, 62, 52))
            c.rect(x - 22, 180, 44, 8, (96, 72, 58))
    table(c, 20, 620, 250, (112, 88, 72))
    for i in range(7):
        plate(c, 66 + i * 84, 249)
    c.rect(318, 232, 5, 16, (232, 222, 196))
    flame(c, 320, 232, 0.6, s)
    c.glow(320, 226, 110, 0.35)


ORDER = [10, 7, 8, 5, 9, 3, 6, 2, 4, 1]


def lamps_return(c, t, s):
    burn = [0.0] * 11 + [1.0]
    for n, i in enumerate(ORDER):
        burn[i] = step(t, 0.08 + n * 0.08, 0.13 + n * 0.08)
    road(c, burn, s, city="land-city")


def last_lamp(c, t, s, lit=None):
    k = step(t, 0.42, 0.52) if lit is None else lit
    c.lay(picture("last-lamp"))
    c.lay(picture("last-lamp-lit"), k=k * (0.95 + 0.05 * math.sin(s * 9)))
    for i in range(3):
        c.lay(cell("last-lamp-windows", i, W, H), k=step(t, 0.6 + 0.1 * i, 0.68 + 0.1 * i) if lit is None else lit)
    c.lay(cell("road-lamp", 0, 48, 80), 368, 233)
    c.lay(cell("road-lamp", 1 + (0, 1, 2, 1, 0, 2)[int(s * 6) % 6], 48, 80), 368, 233, min(1, k * 1.4))
    if lit is None:
        # the hand comes in, waits at the wick, and draws back once the lamp has taken
        reach = step(t, 0.06, 0.36) * (1 - step(t, 0.52, 0.72))
        x, y = 46 + 150 * reach, 364 - 84 * reach
        c.glow(x + 190, y + 20, 58, 0.5 * reach * (1 - k))
        c.lay(cell("last-lamp-hand", int(s * 5) % 2, 206, 124), round(x), round(y))
        # the lamp's near post stands before the taper, so the flame reaches in at the open side
        post = cell("road-lamp", 1 if k > 0.5 else 0, 48, 80).crop((11, 44, 15, 68))
        c.lay(post, 379, 277)


def house_twelve(c, t, s):
    c.sky((30, 30, 54), (74, 62, 76))
    c.rect(0, 0, W, 250, (66, 62, 78))
    for i, x in enumerate((60, 160, 470, 570)):
        folk(c, (2, 6, 2, 6)[i], x, 380, 250, sway=2 * math.sin(s + i), coat=(92, 90, 112), hair=((60, 48, 44), (190, 186, 180))[i % 2])
    person(c, 320, 420, 340, (128, 98, 66), skin=1, hair=(84, 52, 38))
    for x, y, col in ((286, 250, (104, 116, 84)), (346, 300, (140, 80, 62)), (300, 326, (92, 88, 120))):
        c.rect(x, y, 22, 18, col)
    k = step(s, 0, 1)
    lantern(c, 420, 350, 1, s, 2.2, 260)
    c.glow(330, 200, 220, 0.35 * k)


def gates(c, t, s):
    c.sky((60, 70, 116), (240, 176, 120), 170)
    c.hill(160, 14, 90, 1, (96, 98, 110))
    c.rect(0, 180, W, H, (108, 116, 88))
    c.poly([(300, 176), (340, 176), (450, 330), (190, 330)], (170, 142, 108))
    back = 24 * (1 - t)
    for row in range(9, -1, -1):
        near = (9 - row) / 9 + t * 0.25
        y = 186 + 120 * near - back * 0.2
        for q in range(5):
            size = 18 + 54 * near
            x = 320 + (q - 2) * (9 + 38 * near) + 5 * math.sin(row * 2.1 + q)
            folk(c, row * 5 + q * 3, x, y, size, sway=1.2 * math.sin(s * 5 + row + q))
            if (row + q) % 4 == 0:
                c.glow(x + 6, y - size * 0.6, 8 + 16 * near, 0.7)
    wall = (92, 88, 104)
    for x0, w in ((0, 170), (470, 170)):
        c.rect(x0, 20, w, 340, wall)
        for x in range(x0, x0 + w, 34):
            c.rect(x, 6, 20, 16, wall)
    c.rect(170, 20, 300, 36, wall)
    w = 150 * (1 - step(t, 0.02, 0.4) * 0.86)
    for x in (170, 470 - w):
        c.rect(x, 56, w, 304, (88, 60, 46))
        for y in (90, 200, 310):
            c.rect(x, y, w, 8, (56, 50, 56))
    for x in (120, 520):
        lantern(c, x, 200, 1, s, 1.4, 120)


def road_lit(c, t, s):
    # up over the city from its gate, then a slow fade to the whole land; no picture is ever enlarged
    up = -round(180 * (1 - step(t, 0.0, 0.5)))
    c.lay(picture("highsill"), 0, up)
    c.lay(cell("highsill-smoke", int(s * 3) % 3, 560, 310), 80, 42 + up)
    k = step(t, 0.42, 0.62)
    if k > 0:
        land = Canvas()
        road(land, [1.0] * 12, s, city="land-city-lit")
        c.lay(land.im.convert("RGBA"), k=k)


CREDITS = (
    ("Told by", "George, a voice of Kokoro 82M"),
    ("Music", "Kistol, cynicmusic and Kevin MacLeod (incompetech.com)"),
    ("", "\"Enchanted Valley\", \"Midnight Tale\" and"),
    ("", "\"Canon in D for Two Renaissance Harps\""),
    ("", "by Kevin MacLeod, licensed under CC BY 4.0"),
    ("Sounds", "from freesound.org, listed in the game's credits"),
)
PIXEL = str(ART.parents[1] / "public" / "fonts" / "Jersey10-Regular.ttf")


@lru_cache(1)
def lamp_pool():
    """What the lamp lights at the doorsill, as strong as the painted light is there."""
    lit = picture("doorsill").copy()
    lit.alpha_composite(picture("doorsill-lit"))
    more = np.asarray(lit, float)[..., :3].sum(2) - np.asarray(picture("doorsill"), float)[..., :3].sum(2)
    y, x = np.mgrid[0:H, 0:W]
    near = np.clip(1.15 - np.hypot(x - 391, (y - 290) * 1.3) / 120, 0, 1)
    lit.putalpha(Image.fromarray((np.clip(more / 200, 0, 1) * near * 255).astype(np.uint8)))
    return lit


def title(c, t, s):
    """The first picture again, its lamp lit, with the name in its sky; then the credits over the dark."""
    doorsill(c, t, s, 1.0)
    out = step(s, 5.4, 6.6)
    c.lay(picture("title-card"), -7, 0, k=step(s, 0.9, 2.2) * (1 - out))
    if out > 0:
        c.fade(0.82 * out, (10, 9, 22))
        # the lamp itself stays bright over the dimmed picture
        c.lay(lamp_pool(), k=0.75 * out)
        c.lay(cell("road-lamp", 1 + (0, 1, 2, 1, 0, 2)[int(s * 6) % 6], 48, 80), 368, 233)
        words = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(words)
        d.fontmode = "1"
        font = ImageFont.truetype(PIXEL, 20)
        y = 66
        for head, line in CREDITS:
            y += 26 if head else 17
            d.text((104, y), head, font=font, fill=(226, 172, 92), anchor="rs")
            d.text((116, y), line, font=font, fill=(226, 214, 192), anchor="ls")
        c.lay(words, k=step(s, 6.7, 7.6))


def draw(name, t, s):
    c = Canvas()
    globals()[name.replace("-", "_")](c, t, s)
    return c

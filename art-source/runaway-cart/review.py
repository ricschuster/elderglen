"""Review pictures of the Runaway Cart's goat and cart, written to `art-source/build/review/`.

    python3 art-source/runaway-cart/review.py
"""
import glob
import math
import os

import numpy as np
from PIL import Image, ImageDraw

from kit import AX, AY, PLAY, ROOT, px, read

OUT = os.path.join(ROOT, "art-source", "build", "review")
NIGHT = [(20, 26, 66), (36, 50, 112)]
SUNSET = [(92, 58, 120), (226, 110, 84), (250, 190, 110)]
AXLES = (24, 40)  # the wheels' centre columns, 6 above the anchor


def rgba(a):
    return Image.fromarray(px.to_rgba(a), "RGBA")


def sky(w, h, stops):
    t = np.linspace(0, len(stops) - 1, h)
    rows = [[np.interp(v, range(len(stops)), [s[c] for s in stops]) for c in range(3)] for v in t]
    a = np.repeat(np.array(rows, np.uint8)[:, None], w, 1)
    return Image.fromarray(a).convert("RGBA")


def pic(goat=None, cart=True, turn=0):
    """One 64 x 56 picture: cart back, goat, cart front, wheels."""
    im = Image.new("RGBA", (64, 56))
    if cart:
        im.alpha_composite(rgba(read("cart-back")))
    if goat:
        im.alpha_composite(rgba(read(goat)))
    if cart:
        im.alpha_composite(rgba(read("cart-front")))
        for x in AXLES:
            im.alpha_composite(rgba(read(f"wheel-{turn % 4}")), (x - 5, AY - 11))
    return im


def names():
    return sorted(os.path.basename(p)[:-4] for p in glob.glob(PLAY + "/*.png"))


def sheet():
    cells = []
    sheet_goat = px.read_indexed(os.path.join(ROOT, "art-source/animals/goat.png"))[32:64, 0:32]
    ref = Image.new("RGBA", (64, 56))
    ref.alpha_composite(rgba(sheet_goat), (16, 20))
    cells.append(("game goat", ref))
    loose = ("goat-tumble", "goat-look", "goat-hay")
    for n in names():
        if n.startswith("goat"):
            cells.append((n, pic(n, not n.startswith(loose))))
    for n in ("cart-back", "cart-front", "cart-crash"):
        cells.append((n, rgba(read(n))))
    im = Image.new("RGBA", (64, 56))
    for k in range(4):
        im.alpha_composite(rgba(read(f"wheel-{k}")), (4 + 15 * k, 30))
    cells.append(("wheel-0 to -3", im))
    cols = 6
    rows = math.ceil(len(cells) / cols)
    z = 4
    out = Image.new("RGB", (cols * 64 * z, rows * 2 * 56 * z))
    d = ImageDraw.Draw(out)
    for i, (n, im) in enumerate(cells):
        for half, stops in enumerate((NIGHT, SUNSET)):
            s = sky(64, 56, stops)
            ImageDraw.Draw(s).line((0, AY, 63, AY), (150, 160, 190))
            s.alpha_composite(im)
            x, y = i % cols * 64 * z, (i // cols + half * rows) * 56 * z
            out.paste(s.convert("RGB").resize((64 * z, 56 * z), 0), (x, y))
            d.text((x + 6, y + 4), n, (255, 255, 255))
    out.save(os.path.join(OUT, "cart-goat-sheet.png"))
    return out


def moves():
    """Riding, a jump and smooth landing, a hard landing, eating, a crash, at 4x."""
    frames = []
    w, h, rail = 128, 84, 76

    def add(goat, lift=0, tilt=0, cart=True, x=40, extra=(), squash=0):
        t = len(frames)
        s = sky(w, h, NIGHT)
        d = ImageDraw.Draw(s)
        d.line((0, rail, w, rail), (190, 200, 230))
        for k in range(-1, 12):
            bx = k * 12 - t * 4 % 12 if cart else k * 12
            d.rectangle((bx, rail + 2, bx + 4, rail + 4), (76, 50, 46))
        for im, ex, ey in extra:
            s.alpha_composite(im, (ex - AX, ey - AY + rail))
        im = pic(goat, cart, t // 1)
        if squash:
            q = im.resize((64, 56 - squash), 0)
            im = Image.new("RGBA", (64, 56))
            im.alpha_composite(q, (0, round(AY * squash / 56)))
        if tilt:
            im = im.rotate(tilt, Image.NEAREST, center=(AX, AY))
        s.alpha_composite(im, (x - AX, rail - AY - round(lift)))
        frames.append(s.convert("RGB").resize((w * 4, h * 4), 0))

    def ride(n):
        for k in range(n):
            add(f"goat-ride-{k // 3 % 2}")

    def jump(land, hard=False):
        add("goat-crouch", squash=1)
        for k in range(1, 12):
            up = 24 * (1 - ((k - 6) / 6) ** 2)
            add("goat-rise" if k < 5 else "goat-top" if k < 8 else "goat-fall", up, 8 - k * 1.4)
        for k in range(6):
            add(land, squash=(5, 3, 1)[k] if hard and k < 3 else int(k == 0))

    ride(14)
    jump("goat-land-smooth")
    ride(8)
    jump("goat-land-hard", True)
    ride(6)
    for kind in ("goat-eat", "goat-eat-pie"):
        for k in range(8):
            add(f"{kind}-{int(k >= 2) if k < 4 else k // 2 % 2}")
        ride(3)
    for k in range(8):
        add(f"goat-fast-{k // 2 % 2}")
    crash = rgba(read("cart-crash"))
    for k in range(8):
        add(f"goat-tumble-{min(k // 2, 2)}", 26 * (1 - ((k - 3) / 5) ** 2) if k < 8 else 0,
            cart=False, x=46 + k * 5, extra=[(crash, 40, 0)])
    for k in range(10):
        add("goat-tumble-3", cart=False, x=86, extra=[(crash, 40, 0)])
    for k in range(14):
        add(f"goat-look-{int(k in (6, 7))}", cart=False, x=86, extra=[(crash, 40, 0)])
    frames[0].save(os.path.join(OUT, "cart-goat-moves.gif"), save_all=True, loop=0,
                   append_images=frames[1:], duration=80)
    return frames


if __name__ == "__main__":
    sheet()
    print(len(moves()), "frames")

#!/usr/bin/env python3
"""Review sheet for note 136 addendum P1: the eight new Brimmer plans on one PNG.

Run from this folder:  python3 sheet_p1.py
Writes art-source/build/review/p1-plans.png. Shop rooms are greyed so the eye goes to the
new family rooms; every room carries its name; each plan has its map id as a caption.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import plans
from gen import FIX, GID_COLOUR, TILE

IDS = ["general-store-v2", "smithy", "hatter", "inn", "sawmill",
       "burrow-gardener", "burrow-retired", "burrow-young"]
ROWS = [IDS[:4], IDS[4:]]
OUT = Path(__file__).resolve().parents[4] / "art-source" / "build" / "review" / "p1-plans.png"
MAXW, GAP, CAP = 2380, 24, 34


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def colour_of(ch):
    if ch == "#":
        return GID_COLOUR[TILE["wall"]][:3]
    if ch == "D":
        return GID_COLOUR[TILE["door"]][:3]
    if ch == "G":
        return GID_COLOUR[TILE["gate"]][:3]
    if ch == "r":
        return GID_COLOUR[TILE["rug"]][:3]
    if ch in FIX:
        return GID_COLOUR[FIX[ch]][:3]
    return GID_COLOUR[TILE["floor"]][:3]


def grey(c):
    g = int(0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2])
    return tuple(int(0.35 * v + 0.65 * (g * 0.5 + 125)) for v in (g, g, g))


def render(p, s):
    p.build()
    im = Image.new("RGB", (p.w * s, p.h * s), (245, 245, 245))
    d = ImageDraw.Draw(im)
    shop = [r for r in getattr(p, "rooms", []) if r[5]]
    def is_shop(x, y):
        return any(r[1] <= x + p.ox <= r[3] and r[2] <= y + p.oy <= r[4] for r in shop)
    for y in range(p.h):
        for x in range(p.w):
            ch = p.grid[y][x]
            if ch == " ":
                continue
            c = colour_of(ch)
            if ch != "#" and is_shop(x, y):
                c = grey(c)
            if ch in FIX:
                d.rectangle([x * s, y * s, x * s + s - 1, y * s + s - 1],
                            fill=(grey(GID_COLOUR[3][:3]) if is_shop(x, y) else GID_COLOUR[3][:3]))
            d.rectangle([x * s, y * s, x * s + s - 1, y * s + s - 1], fill=c)
    for n, x, y in p.tile_marks():
        d.ellipse([x * s + s // 3, y * s + s // 3, x * s + s - s // 3, y * s + s - s // 3],
                  fill=(255, 230, 0))
    f = font(max(11, s - 3))
    for label, x0, y0, x1, y1, sh in getattr(p, "rooms", []):
        if not label:
            continue
        cx = ((x0 + x1 + 1) / 2 - p.ox) * s
        cy = ((y0 + y1 + 1) / 2 - p.oy) * s
        w = d.textlength(label, font=f)
        d.rectangle([cx - w / 2 - 3, cy - s / 2, cx + w / 2 + 3, cy + s / 2], fill=(255, 255, 255))
        d.text((cx - w / 2, cy - s / 2 + 1), label, fill=(150, 150, 150) if sh else (20, 20, 20), font=f)
    return im


def main():
    by_id = {p.name: p for p in plans.ALL}
    for s in range(18, 8, -1):
        ims = {i: render(by_id[i], s) for i in IDS}
        widths = [sum(ims[i].width for i in row) + GAP * (len(row) + 1) for row in ROWS]
        if max(widths) <= MAXW:
            break
    heights = [max(ims[i].height for i in row) + CAP + GAP for row in ROWS]
    sheet = Image.new("RGB", (max(widths), sum(heights) + GAP), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    cf = font(24)
    y0 = GAP
    for row, h in zip(ROWS, heights):
        x = GAP
        for i in row:
            d.text((x, y0), f"{i}  ({by_id[i].w} by {by_id[i].h})", fill=(0, 0, 0), font=cf)
            sheet.paste(ims[i], (x, y0 + CAP))
            x += ims[i].width + GAP
        y0 += h
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT)
    print(OUT, sheet.size, "scale", s)


if __name__ == "__main__":
    main()

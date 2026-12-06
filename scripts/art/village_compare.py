"""The village comparison sheet (note 126, the owner's ask 2026-12-06c): every village building
on one ground line at one scale over a 16 px tile grid, its door foot marked, a spring row and a
winter row. Reads the source pictures under art-source/objects/ and the anchors from
export_glimpse.py's BUILDINGS list, so it follows the art as it changes.

    python3 scripts/art/village_compare.py [--scale 2] [--no-grid] [--out art-source/build/review/village-compare.png]
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "art"))
import px  # noqa: E402
import export_glimpse as eg  # noqa: E402

# Left to right: civic, then the shops, then the homes. Keys are BUILDINGS keys without -spring.
ORDER = [
    "long-table-restored", "long-table-wing-restored", "inn", "outpost", "library", "healer",
    "store", "hatter", "smithy", "sawmill", "burrow-young", "burrow-retired", "burrow-gardener",
]
GAP = 16  # one tile between pictures
TILE = 16


def picture(rel, season):
    stem, ext = os.path.splitext(rel)
    own = os.path.join(ROOT, "art-source", f"{stem}-{season}{ext}")
    path = own if season != "spring" and os.path.exists(own) else os.path.join(ROOT, "art-source", rel)
    return px.read_indexed(path)


def row(items, season, pal):
    pics = [(k, picture(rel, season), a) for k, rel, a in items]
    above = max(a[1] + 1 for _, _, a in pics)  # tallest reach above the ground line
    width = sum(p.shape[1] for _, p, _ in pics) + GAP * (len(pics) + 1)
    width = (width + TILE - 1) // TILE * TILE
    height = (above + 2 * TILE + TILE - 1) // TILE * TILE
    ground = height - 2 * TILE  # the ground line, on a tile edge
    bg = (96, 128, 80) if season == "spring" else (150, 160, 170)
    img = np.zeros((height, width, 4), np.uint8)
    img[:, :] = (*bg, 255)
    doors = []
    x = GAP
    for key, p, (ax, ay) in pics:
        # snap the door foot to a tile edge so every door sits on the grid as in the map
        left = x + (TILE - (x + ax) % TILE) % TILE
        top = ground - ay - 1
        rgba = px.to_rgba(p, pal)
        h, w = p.shape
        y0 = max(top, 0)
        sub = rgba[y0 - top:, :]
        mask = sub[:, :, 3] > 0
        region = img[y0:y0 + sub.shape[0], left:left + w]
        region[mask] = sub[mask]
        doors.append((key, left + ax, left, w))
        x = left + w + GAP
    return img[:, :max(x, width)], ground, doors


def main():
    grid = "--no-grid" not in sys.argv
    scale = int(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 2
    out = (sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv
           else os.path.join(ROOT, "art-source", "build", "review", "village-compare.png"))
    table = {k[: -len("-spring")]: (rel, a) for k, rel, a in eg.BUILDINGS}
    items = [(k, *table[k]) for k in ORDER if k in table]
    rows = []
    for season, pal in (("spring", px.variant_palette("home")), ("winter", px.variant_palette("home-winter"))):
        img, ground, doors = row(items, season, pal)
        rows.append((season, img, ground, doors))
    width = max(r[1].shape[1] for r in rows)
    label_h = 14
    total_h = sum(r[1].shape[0] + label_h for r in rows)
    sheet = Image.new("RGBA", (width * scale, total_h * scale), (40, 40, 40, 255))
    draw = ImageDraw.Draw(sheet)
    y = 0
    for season, img, ground, doors in rows:
        part = Image.fromarray(img).resize((img.shape[1] * scale, img.shape[0] * scale), Image.NEAREST)
        sheet.paste(part, (0, (y + label_h) * scale))
        oy = (y + label_h) * scale
        # tile grid, faint, over the whole row (off with --no-grid)
        for gx in (range(0, img.shape[1] + 1, TILE) if grid else ()):
            draw.line([(gx * scale, oy), (gx * scale, oy + img.shape[0] * scale)], fill=(0, 0, 0, 40))
        for gy in (range(0, img.shape[0] + 1, TILE) if grid else ()):
            draw.line([(0, oy + gy * scale), (img.shape[1] * scale, oy + gy * scale)], fill=(0, 0, 0, 40))
        # ground line
        gl = oy + (ground) * scale
        draw.line([(0, gl), (img.shape[1] * scale, gl)], fill=(255, 230, 120, 255), width=1)
        draw.text((4, y * scale + 2), f"{season}: one ground line, {'16 px grid, ' if grid else ''}red tick = door foot", fill=(255, 255, 255, 255))
        for key, dx, left, w in doors:
            cx = dx * scale + scale // 2
            draw.polygon([(cx - 4, gl + 10), (cx + 4, gl + 10), (cx, gl + 2)], fill=(220, 40, 40, 255))
            tiles = f"{w // TILE}w"
            draw.text((left * scale, gl + 14), f"{key} ({tiles})", fill=(255, 255, 255, 255))
        y += img.shape[0] + label_h
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    print("wrote", os.path.relpath(out, ROOT), sheet.size)


if __name__ == "__main__":
    main()

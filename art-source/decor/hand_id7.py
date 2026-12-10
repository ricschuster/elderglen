"""ID7 (note 115): decor finish batch 3, the eight chests, stills and paint layers.

ID7c (owner ruling 2026-12-10): upright boxes seen from above at an angle, the lid's top face
the upper part, the bands the full height, the lock in the middle of the front. Chest 20 tall and
14 wide, big chest 24 and 15 (a fuller rounded lid, small feet), open chest 24 and open big chest
28 (the same box, the lid raised up behind showing its inner face in shade, a dark inside); feet
on row 31 of a 16x32 cell. The four stone chests are the same grids in another KEY (a recolour). This
pass finishes them by hand in the IR16b1 method: one character per pixel in each GRID, each KEY
maps a character to a (ramp, step) of the home palette, '.' is index 0.

Paint layers (owner ruling): players paint chests in 20 colours, the paint shows on the body only.
The body characters (`BODY`) are the lid and box surfaces, the open lid's inner face and the
back inner wall included;
everything else (outline, bands, lock, the dark inside) is trim. From the same grid, by character
class, each piece also gets:

- `<key>-paint.png`: the body in pale neutral greys (`PAINT`, one grey per body tone, so the
  still's light and shade survive the game's multiply tint), transparent elsewhere (RGBA).
- `<key>-trim.png`: the trim in its normal colours, transparent elsewhere (indexed, as the still).

Writes `art-source/decor/tall/<key>.png` and the two layers for the eight, and pastes only the
eight still cells into `art/placed/placed-decor-tall.png` (every other cell untouched).

    python3 art-source/decor/hand_id7.py [--review]

`--review` also renders `art-source/build/review/id7-chests.png`: the c14 keg, the player and the
eight at 8x on a light floor, then at 3x, then at 1x on grass and on a wood floor, every sprite
on the game's ground shadow; then a 3x row of the wood chest and big chest painted in six colours
(paint multiplied by the colour, trim on top) beside the same six as a whole picture tint; then
a 3x row of the four open chests painted in the six colours.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id3 as h3  # noqa: E402

dt, hk, px = h3.dt, h3.hk, h3.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "id7-chests.png")

# Body tones, light to dark. Paint takes these; every other character is trim.
BODY = "HLbsfgV"
# The paint greys per body tone: lit near white, the form shadow a mid grey.
PAINT = {"H": 255, "L": 236, "b": 204, "s": 166, "f": 128, "g": 166, "V": 100}

# Trim shared by both materials: outline, dark iron bands, a brass lock, the dark inside.
TRIM = {
    "O": ("timber", 0),  # outline, the darkest value
    "Z": ("silver", 2),  # band, lit (ID7d: one step darker, dark iron as the reference)
    "A": ("silver", 1),  # band, base
    "K": ("silver", 0),  # band, in shade at the foot
    "Y": ("gold", 4),    # lock, the glint
    "y": ("gold", 3),    # lock, base brass
    "u": ("gold", 2),    # lock, shade
}

# A sturdy warm chest wood: `hair` 3 base, a red brown two steps below the keg's honey
# (`hair` 5), so it reads as a brown chest, not a barrel, and the brass lock pops.
WOOD = dict(TRIM, **{
    "H": ("amber", 3),   # highlight clusters
    "L": ("hair", 4),    # lit
    "b": ("hair", 3),    # base
    "s": ("hair", 2),    # shade
    "f": ("hair", 1),    # form shadow, the underside
    "g": ("hair", 2),    # a grain mark
    "V": ("hair", 1),    # the back inner wall, body: it takes the paint
    "B": ("trim", 1),    # the right inner wall, a step out of the void (trim)
    "X": ("trim", 0),    # the inside, a near black void (trim)
})

# Cool grey stone on `wool` (the stone family), bands and lock as the wood chest.
STONE = dict(TRIM, **{
    "H": ("wool", 5),
    "L": ("wool", 4),
    "b": ("wool", 3),
    "s": ("wool", 2),
    "f": ("wool", 1),
    "g": ("wool", 3),    # no grain on stone (it read as a crack): the base
    "V": ("wool", 1),
    "B": ("wool", 0),
    "X": ("silver", 0),  # a cool near black void, not the wood's maroon
})

# 20 px, 14 wide: an upright box seen from above, the lid's top face the upper half,
# two iron bands the full height, the lock in the middle of the front, hung from the seam.
CHEST = [
    "...OOOOOOOOOO...",  # 12 the lid's far edge, rounded corners
    "..OZAHHLLLLZAO..",  # 13 the lid's top face, a highlight cluster top left
    ".OLZAHHLLLLZAsO.",  # 14
    ".OLZAHLLLLLZAsO.",  # 15
    ".OLZALLLLLLZAsO.",  # 16
    ".OLZALLLLLLZAsO.",  # 17
    ".OLZALLLLLbZAsO.",  # 18
    ".OLZALLLLbbZAsO.",  # 19
    ".ObZAbbbbbbZAsO.",  # 20
    ".ObAAbbbbbbAAfO.",  # 21 the lid's front
    ".OsAAssssssAAfO.",  # 22 curving under
    ".OOOOOOOOOOOOOO.",  # 23 the seam
    ".OsAAsYyyusAAfO.",  # 24 the box in the lid's shadow, the lock
    ".OLAAbyOOubAAfO.",  # 25 the keyhole
    ".OHAAbuuuubAAfO.",  # 26
    ".OHAAbbbbbbAAfO.",  # 27
    ".OLAAbbbggbAAfO.",  # 28 one grain mark
    ".OLAAbbbbbbAAfO.",  # 29
    ".OfKKffffffKKfO.",  # 30 the form shadow
    ".OOOOOOOOOOOOOO.",  # 31
]

# 24 px, 15 wide (one column right of centre): a fuller rounded lid, small feet.
BIG_CHEST = [
    ".....OOOOOOO....",  # 8 the fuller rounded lid's crown
    "...OOHHHLLLLOO..",  # 9
    "..OZAHHLLLLLZAO.",  # 10 the lid's top face, bands over it
    ".OLZAHLLLLLLZAsO",  # 11
    ".OLZALLLLLLLZAsO",  # 12
    ".OLZALLLLLLLZAsO",  # 13
    ".OLZALLLLLLLZAsO",  # 14
    ".OLZALLLLLLbZAsO",  # 15
    ".OLZALLLLLbbZAsO",  # 16
    ".ObZAbbbbbbbZAsO",  # 17
    ".ObAAbbbbbbbAAfO",  # 18 the lid's front
    ".OsAAsssssssAAfO",  # 19
    ".OOOOOOOOOOOOOOO",  # 20 the seam
    ".OsAAsYyyyusAAfO",  # 21 the lock
    ".OLAAbyyOyubAAfO",  # 22 the keyhole
    ".OHAAbuuOuubAAfO",  # 23
    ".OHAAbbbbbbbAAfO",  # 24
    ".OLAAbbbbbbbAAfO",  # 25
    ".OLAAbbbbggbAAfO",  # 26 one grain mark
    ".OLAAbbbbbbbAAfO",  # 27
    ".ObAAbbbbbbbAAfO",  # 28
    ".OfKKfffffffKKfO",  # 29 the form shadow
    ".OffOOOOOOOOOffO",  # 30 small feet at the corners
    "..OO.........OO.",  # 31
]

# 24 px: the chest's box with the lid raised up behind, a dark inside.
OPEN_CHEST = [
    "...OOOOOOOOOO...",  # 8 the raised lid's far edge
    "..OZAHHLLLLZAO..",  # 9 its rim, the band ends wrapping it
    ".OLbbbbbbbbbbsO.",  # 10 the lip's underside
    ".OLssssssssssfO.",  # 11 the lid's inner face, in shade, its lit left edge
    ".OLssssssssssfO.",  # 12
    ".OLssssssssssfO.",  # 13
    ".OLssssssssssfO.",  # 14
    ".OLffffffffffsO.",  # 15 darker toward the hinge
    ".ObffffffffffsO.",  # 16
    "..OAAffffffAAO..",  # 17 the hinge line, two iron hinges, the lid's corners cut in
    ".OLLLLLLLLLLLsO.",  # 18 the box's back rim, lit
    ".OLVVVVVVVVVVsO.",  # 19 the back inner wall, dark
    ".OLXXXXXXXXXBsO.",  # 20 the void, the right inner wall a step out of it
    ".OLXXXXXXXXXBsO.",  # 21
    ".OLXXXXXXXXXXsO.",  # 22
    ".OHZALLLLLLZAsO.",  # 23 the front rim's top edge, lit, the bands
    ".ObAAbYyyubAAfO.",  # 24 the box front as the closed chest's, the lock
    ".OLAAbyOOubAAfO.",  # 25
    ".OHAAbuuuubAAfO.",  # 26
    ".OHAAbbbbbbAAfO.",  # 27
    ".OLAAbbbggbAAfO.",  # 28
    ".OLAAbbbbbbAAfO.",  # 29
    ".OfKKffffffKKfO.",  # 30 the form shadow
    ".OOOOOOOOOOOOOO.",  # 31
]

# 28 px: the big chest's box with the dome raised up behind.
OPEN_BIG_CHEST = [
    ".....OOOOOOO....",  # 4 the raised dome's far edge
    "...OOHHLLLLLOO..",  # 5
    "..OZAHLLLLLLZAO.",  # 6 its rim, the band ends wrapping it
    ".OLbbbbbbbbbbbsO",  # 7 the lip's underside
    ".OLsssssssssssfO",  # 8 the lid's inner face, in shade
    ".OLsssssssssssfO",  # 9
    ".OLsssssssssssfO",  # 10
    ".OLsssssssssssfO",  # 11
    ".OLfffffffffffsO",  # 12 darker toward the hinge
    ".ObfffffffffffsO",  # 13
    "..OAAfffffffAAO.",  # 14 the hinge line
    ".OLLLLLLLLLLLLsO",  # 15 the box's back rim, lit
    ".OLVVVVVVVVVVVsO",  # 16 the back inner wall
    ".OLXXXXXXXXXXBsO",  # 17 the void, the right inner wall
    ".OLXXXXXXXXXXBsO",  # 18
    ".OLXXXXXXXXXXXsO",  # 19
    ".OHZALLLLLLLZAsO",  # 20 the front rim's top edge
    ".ObAAbYyyyubAAfO",  # 21 the box front as the closed big chest's, the lock
    ".OLAAbyyOyubAAfO",  # 22
    ".OHAAbuuOuubAAfO",  # 23
    ".OHAAbbbbbbbAAfO",  # 24
    ".OLAAbbbbbbbAAfO",  # 25
    ".OLAAbbbbggbAAfO",  # 26 the grain mark on the closed big chest's row (ID7d)
    ".OLAAbbbbbbbAAfO",  # 27
    ".ObAAbbbbbbbAAfO",  # 28
    ".OfKKfffffffKKfO",  # 29
    ".OffOOOOOOOOOffO",  # 30 small feet
    "..OO.........OO.",  # 31
]

PIECES = {
    "chest-chest": (CHEST, WOOD),
    "chest-big-chest": (BIG_CHEST, WOOD),
    "chest-open-chest": (OPEN_CHEST, WOOD),
    "chest-open-big-chest": (OPEN_BIG_CHEST, WOOD),
    "chest-stone-chest": (CHEST, STONE),
    "chest-big-stone-chest": (BIG_CHEST, STONE),
    "chest-open-stone-chest": (OPEN_CHEST, STONE),
    "chest-open-big-stone-chest": (OPEN_BIG_CHEST, STONE),
}
HEIGHTS = {"chest-chest": 20, "chest-big-chest": 24, "chest-open-chest": 24,
           "chest-open-big-chest": 28}
PAINT_SAMPLES = [0xE05A5A, 0x58A0E8, 0x6CC860, 0xFFFFFF, 0x303038, 0xA07850]


def body_mask(rows):
    grid = ["." * dt.W] * (dt.H - len(rows)) + rows
    return np.array([[ch in BODY for ch in row] for row in grid])


def layers(rows, still, key):
    """Paint (RGBA greys) and trim (indexed) from the same grid, by character class."""
    grey = dict(PAINT, g=PAINT["b"] if key["g"] == key["b"] else PAINT["g"])
    body = body_mask(rows)
    grid = ["." * dt.W] * (dt.H - len(rows)) + rows
    paint = np.zeros((dt.H, dt.W, 4), np.uint8)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in BODY:
                paint[y, x] = (grey[ch],) * 3 + (255,)
    trim = np.where(body, 0, still).astype(np.uint8)
    p, t, s = paint[..., 3] > 0, trim > 0, still > 0
    assert not (p & t).any(), "paint and trim overlap"
    assert ((p | t) == s).all(), "paint and trim do not cover the still exactly"
    assert (trim[t] == still[t]).all(), "trim differs from the still"
    return paint, trim


def tinted(rgba, colour):
    """The game's multiply tint (Phaser setTint) on an RGBA sprite."""
    c = np.array([(colour >> 16) & 255, (colour >> 8) & 255, colour & 255], np.float32) / 255
    out = rgba.astype(np.float32)
    out[..., :3] *= c
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), "RGBA")


def review(built, lay):
    pal = px.variant_palette("home")
    rgba = {n: px.to_rgba(a, pal) for n, a in built.items()}
    keg = Image.fromarray(px.to_rgba(np.array(Image.open(hk.PNG)), pal), "RGBA")
    ims = [keg, hk.player()] + [Image.fromarray(rgba[n], "RGBA") for n in built]
    grass, floor, light = (120, 140, 70, 255), (110, 80, 55, 255), (224, 218, 200, 255)
    painted, whole = [keg, hk.player()], [keg, hk.player()]
    for n in ("chest-chest", "chest-big-chest"):
        paint, trim = lay[n]
        for c in PAINT_SAMPLES:
            im = tinted(paint, c)
            im.alpha_composite(Image.fromarray(px.to_rgba(trim, pal), "RGBA"))
            painted.append(im)
            whole.append(tinted(rgba[n], c))
    opened = [keg, hk.player()]
    for n in ("chest-open-chest", "chest-open-big-chest", "chest-open-stone-chest",
              "chest-open-big-stone-chest"):
        paint, trim = lay[n]
        for c in PAINT_SAMPLES:
            im = tinted(paint, c)
            im.alpha_composite(Image.fromarray(px.to_rgba(trim, pal), "RGBA"))
            opened.append(im)
    rows = [[h3.scene(ims, 8, light, "grass", 32)],
            [h3.scene(ims, 3, light, "grass", 12)],
            [h3.scene(ims, 1, grass, "grass", 6), h3.scene(ims, 1, floor, "dirt", 6)],
            [h3.scene(painted, 3, light, "grass", 12), h3.scene(whole, 3, light, "grass", 12)],
            [h3.scene(opened, 3, light, "grass", 12)]]
    pad = 16
    w = max(sum(p.width + pad for p in r) + pad for r in rows)
    h = sum(max(p.height for p in r) + pad for r in rows) + pad
    out = Image.new("RGBA", (w, h), (60, 60, 60, 255))
    y = pad
    for r in rows:
        x = pad
        for p in r:
            out.alpha_composite(p, (x, y))
            x += p.width + pad
        y += max(p.height for p in r) + pad
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)


def main():
    built, lay = {}, {}
    for n, (g, k) in PIECES.items():
        assert len(g) == HEIGHTS[n.replace("stone-", "")], n
        built[n] = h3.build(g, k)
        lay[n] = layers(g, built[n], k)
    for n, a in built.items():
        px.write_indexed(a, os.path.join(h3.TALL, n + ".png"))
        Image.fromarray(lay[n][0], "RGBA").save(os.path.join(h3.TALL, n + "-paint.png"))
        px.write_indexed(lay[n][1], os.path.join(h3.TALL, n + "-trim.png"))
    h3.paste(built)
    print("wrote and pasted", len(built), "chests with paint and trim layers")
    if "--review" in sys.argv:
        review(built, lay)
        print("review", REVIEW)
        for n, a in built.items():
            print(n, hk.bbox_bands(a))


if __name__ == "__main__":
    main()

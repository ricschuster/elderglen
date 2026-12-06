"""Key frame 1, the farm yard (note 125): K2 ground shapes, then the K1 grade.

Reads the frames of scripts/playtest/keyframe-farm-yard.mjs from <dir> (today.png,
full.png, ground.png, compose.json), works on the ground at 1x (the 3x frame on its world
pixel grid, nearest neighbour), and:

- gives the earth (dirt) areas wandering outlines: the mask is rounded and its edge grown
  and eaten by a smooth noise field, so no edge runs straight for more than about four tiles;
- refills every changed pixel from our own earth or grass in the same frame, copied from
  a pixel a whole number of tiles (16 px) away, so the textures stay continuous;
- lets open grass rest: flower and speck pixels far from any edge are refilled with grass;
- adds note 99 rule 5's edge: a 1 to 2 px darker lip on the dirt side and 1 to 3 px grass
  blade tips hanging over it;
- keeps the path from the cottage door to the cart track whole and lifts it a little, so
  it reads as the lightest, main path.

The new ground goes into the full frame wherever the pixel is ground, back to 3x, then
mock_grade.grade (version 3). Writes to art-source/build/review/:
keyframe-farm-yard.png, keyframe-farm-yard-values.png, keyframe-farm-yard-before-after.png.

    python3 scripts/art/keyframe_ground.py <dir> [suffix]

Since steps 1 to 6 are built, the game's own frame already carries K1 (colour v3), K2, K4,
K5 and K6, so the default mode (game built) writes the composed frame as it is: the K3
litter moves from the playtest script, and nothing regraded (a second grade would double
the colour). KF_REGRADE=1 runs the original first round pipeline below on an old frame.
[suffix] ("" or "-t2") goes on the output names: keyframe-farm-yard<suffix>.png, its grey
copy -values, and the side by side with today's frame -before-after.

A target picture, not art that ships.
"""

import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
import mock_grade  # noqa: E402

TILE = 16
REVIEW = os.path.join(os.path.dirname(__file__), "../../art-source/build/review")
# The main path in world pixels: the door step, then east to the cart track.
MAIN_PATH = [(986, 190, 1016, 236), (986, 209, 1330, 238)]
# The big earth patch south of the main path (round 2: half its area, cut off by grass).
PATCH_BOX = [(860, 196, 985, 390), (985, 238, 1165, 390)]
STRIP = 8
# The farm's north wall and its fence, down to the wall foot, in world pixels.
WALL = (785, 0, 1240, 64)  # grass strip between the main path and the patch, in 1x px


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(float) / 255


def grid_offset(img):
    """The world pixel grid's offset at 3x: the one whose 3x3 blocks are most uniform."""
    best = None
    for oy in range(3):
        for ox in range(3):
            h, w = (img.shape[0] - oy) // 3, (img.shape[1] - ox) // 3
            b = img[oy : oy + 3 * h, ox : ox + 3 * w].reshape(h, 3, w, 3, 3)
            e = np.abs(b - b[:, :1, :, :1]).sum()
            if best is None or e < best[0]:
                best = (e, ox, oy)
    return best[1], best[2]


def down(img, ox, oy):
    h, w = (img.shape[0] - oy) // 3, (img.shape[1] - ox) // 3
    return img[oy : oy + 3 * h : 3, ox : ox + 3 * w : 3].copy()


def shift(m, dy, dx, fill=False):
    out = np.full_like(m, fill)
    h, w = m.shape
    out[max(dy, 0) : h + min(dy, 0), max(dx, 0) : w + min(dx, 0)] = m[
        max(-dy, 0) : h + min(-dy, 0), max(-dx, 0) : w + min(-dx, 0)
    ]
    return out


def dilate(m, r=1):
    for _ in range(r):
        n = m.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n |= shift(m, dy, dx)
        m = n
    return m


def dist(m, cap=16):
    """Steps from each pixel to the nearest True pixel of m (4 connected), capped."""
    d = np.where(m, 0, cap).astype(float)
    cur = m.copy()
    for i in range(1, cap):
        nxt = dilate(cur)
        d[nxt & ~cur] = i
        cur = nxt
    return d


def blur(a, r):
    """Gaussian blur (separable, edges held)."""
    k = np.exp(-0.5 * (np.arange(-3 * int(np.ceil(r)), 3 * int(np.ceil(r)) + 1) / r) ** 2)
    k /= k.sum()
    p = len(k) // 2
    a = np.pad(a.astype(float), p, mode="edge")
    a = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 1, a)


def noise(h, w, cell, seed):
    rng = np.random.default_rng(seed)
    g = rng.uniform(-1, 1, (h // cell + 3, w // cell + 3)).astype(np.float32)
    im = Image.fromarray(g, mode="F").resize(
        ((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC
    )
    return np.asarray(im)[cell : cell + h, cell : cell + w]


def hsv(img):
    return mock_grade.rgb2hsv(img)


def refill(img, need, source_ok, max_tiles=4):
    """Copy each needed pixel from the nearest pixel a whole number of tiles away that the
    source mask allows. Returns the pixels left unfilled."""
    offs = sorted(
        ((dy * TILE, dx * TILE) for dy in range(-max_tiles, max_tiles + 1)
         for dx in range(-max_tiles, max_tiles + 1) if dy or dx),
        key=lambda o: o[0] ** 2 + o[1] ** 2,
    )
    src = img.copy()
    left = need.copy()
    for dy, dx in offs:
        if not left.any():
            break
        ok = shift(source_ok, dy, dx) & left
        moved = np.zeros_like(img)
        for c in range(3):
            moved[..., c] = shift(src[..., c], dy, dx, 0.0)
        img[ok] = moved[ok]
        left &= ~ok
    return left


def components(m):
    """Label 4 connected regions of m; returns the label array and each label's size."""
    from collections import deque

    lab = np.zeros(m.shape, np.int32)
    sizes = [0]
    h, w = m.shape
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]:
            continue
        n = len(sizes)
        lab[y0, x0] = n
        q = deque([(y0, x0)])
        size = 0
        while q:
            y, x = q.popleft()
            size += 1
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    q.append((yy, xx))
        sizes.append(size)
    return lab, np.array(sizes)


def rect_mask(h, w, wx0, wy0, rects):
    m = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in rects:
        m[max(0, int(y0 - wy0)) : max(0, int(y1 - wy0)), max(0, int(x0 - wx0)) : max(0, int(x1 - wx0))] = True
    return m


def tree_grade(img):
    """Trees: today's value, darks held off black (floor about 0.18), then only version 3's rich shade
    bend (saturation up, greens to teal, warm to wine) and its muted golden lights."""
    h, s, v = (c.copy() for c in np.moveaxis(mock_grade.rgb2hsv(img), 2, 0))
    v = np.maximum(v, 0.18 + 0.25 * v)  # today's value, darks held off black
    shade = np.clip((0.62 - v) / 0.42, 0, 1)
    hd = (h * 360) % 360
    green = (hd >= 60) & (hd < 190)
    warm = (hd < 60) | (hd >= 330)
    # Conifers and yews (base hue past about 140) bend only a little and stay green.
    h0 = h.copy()
    cool = hd > 140
    s = np.clip(s + shade * np.where(cool, 0.2, 0.45) * (s > 0.08), 0, 1)
    h[green] += (shade * np.where(cool, 0.015, 0.06))[green]
    h[green] = np.minimum(h[green], np.maximum(160 / 360, h0[green]))
    h[warm] -= shade[warm] * 0.05
    s[v > 0.8] *= 0.9
    return mock_grade.hsv2rgb(np.stack([h, s, np.clip(v, 0, 1)], -1))


def longest_straight(mask, grass):
    """Longest straight run, in px, of the dirt and grass outline along a row or a column."""
    best = 0
    for m, gr in ((mask, grass), (mask.T, grass.T)):
        edge = m & shift(gr, 1, 0)  # dirt with grass just above (or to the left)
        for row in edge:
            run = 0
            for v in row:
                run = run + 1 if v else 0
                best = max(best, run)
    return best


def game_built(d, suffix):
    today = load(f"{d}/today.png")
    full = load(f"{d}/full.png")
    os.makedirs(REVIEW, exist_ok=True)
    img = Image.fromarray((full * 255).astype(np.uint8))
    img.save(f"{REVIEW}/keyframe-farm-yard{suffix}.png")
    img.convert("L").save(f"{REVIEW}/keyframe-farm-yard{suffix}-values.png")
    t = Image.fromarray((today * 255).astype(np.uint8))
    hw = (t.width // 2, t.height // 2)
    ba = Image.new("RGB", (hw[0] * 2, hw[1]))
    ba.paste(t.resize(hw, Image.LANCZOS), (0, 0))
    ba.paste(img.resize(hw, Image.LANCZOS), (hw[0], 0))
    ba.save(f"{REVIEW}/keyframe-farm-yard{suffix}-before-after.png")
    print("today:    ", mock_grade.stats(today))
    print("key frame:", mock_grade.stats(full))
    print("approved:  value spread 0.21, over 0.8 17%, saturation over 0.7 26%")
    print("changed px (key vs today):", f"{100 * (np.abs(today - full).sum(2) > 0.05).mean():.1f}%")


def main():
    d = sys.argv[1]
    if not os.environ.get("KF_REGRADE"):
        return game_built(d, sys.argv[2] if len(sys.argv) > 2 else "")
    today = load(f"{d}/today.png")
    full3 = load(f"{d}/full.png")
    ground3 = load(f"{d}/ground.png")
    compose = json.load(open(f"{d}/compose.json"))
    view = compose["view"]
    ox, oy = grid_offset(ground3)
    g = down(ground3, ox, oy)
    f = down(full3, ox, oy)
    h, w = g.shape[:2]
    # world pixel of 1x pixel (0, 0)
    wx0, wy0 = view[0] + ox / 3, view[1] + oy / 3

    x = hsv(g)
    hue, sat, val = x[..., 0] * 360, x[..., 1], x[..., 2]
    dirt_px = (hue > 15) & (hue < 55) & (sat > 0.12)
    grass_px = (hue >= 55) & (hue < 170) & (sat > 0.1)
    water = (hue >= 170) & (hue < 260) & (sat > 0.15)
    # Earth areas: dirt pixels that hold together (drop specks, twigs and flower centres).
    soft = blur(dirt_px.astype(float), 2.0)
    dirt = soft > 0.5
    dirt = ~dilate(~dilate(dirt, 2), 2)  # close small gaps
    big = blur(dirt.astype(float), 6) > 0.25
    dirt &= big
    # Built ground features (the wall, its fence, the brick patch) stay out of K2 and out of
    # the ground lift: grey stone clumps closed over the fence between them, plus small
    # isolated dirt hued blobs.
    lowsat = (sat < 0.22) & ~water & (val > 0.12)
    built = blur(lowsat.astype(float), 2) > 0.5
    built = ~dilate(~dilate(built, 4), 4)
    lab, sizes = components(built)
    built = (sizes[lab] >= 80) & built
    lab, sizes = components(dirt)
    blobs = dirt & (sizes[lab] < 400)
    built |= dilate(blobs, 2) | rect_mask(h, w, wx0, wy0, [WALL])
    dirt &= ~built
    grass = ~dirt & ~built & (blur(grass_px.astype(float), 2) > 0.5)

    path = rect_mask(h, w, wx0, wy0, MAIN_PATH) & dilate(dirt, 3)
    box = rect_mask(h, w, wx0, wy0, PATCH_BOX)

    # Wandering outline: a rounded signed distance plus smooth noise of two sizes.
    sd = dist(dirt) - dist(~dirt)  # > 0 outside the dirt
    sd = blur(sd, 4.0)
    n = 9.0 * noise(h, w, 40, 1) + 3.0 * noise(h, w, 12, 2) + 1.0 * noise(h, w, 5, 4)
    new = (sd + n) < 0.5
    new |= path & (dist(~path) > 2)  # the main path's core is never eaten
    # The patch: the main path keeps a wandering rim of its own, a grass strip parts the
    # patch from it, and the patch is eaten back to about half its area.
    pn = 2.0 * noise(h, w, 16, 7) + 0.8 * noise(h, w, 5, 8)
    sdp = blur(dist(path) - dist(~path), 1.5) + pn  # > 0 outside the path
    on_path = sdp < 0.5
    patch0 = dirt & box & ~on_path
    area0 = patch0.sum()
    # a softer field than the other edges, so the smaller patch stays one rounded shape
    sdb = blur(dist(dirt & box & ~on_path, 24) - dist(~(dirt & box & ~on_path), 24), 7)
    for k in np.arange(0, 30, 0.5):
        patch = (sdb + 0.6 * n + k < 0.5) & box & (sdp >= STRIP)
        if patch.sum() <= 0.5 * area0:
            break
    new = np.where(box, (on_path & dilate(dirt, 3)) | patch, new)
    # Only reshape where earth meets grass; walls, water and stone keep their edges.
    can = (grass | dirt) & ~dilate(water, 2) & ~built
    new = np.where(can, new, dirt)
    new = ~dilate(~dilate(new, 2), 2)  # no small notches or grass islands
    new = dilate(~dilate(~new, 2), 2)  # no small dirt islands
    new = np.where(can, new, dirt)

    out = g.copy()
    deep_dirt = dirt & (dist(~dirt) > 3)
    deep_grass = grass & (dist(dirt) > 4) & ~water
    # The old outline's baked rim (lip and tips) goes too, on both sides of it.
    rim = can & (dist(dirt, 5) <= 3) & (dist(~dirt, 5) <= 3)
    left1 = refill(out, new & (~dirt | rim), deep_dirt)
    if os.environ.get("KF_DEBUG"):
        ys, xs = np.nonzero(left1)
        print("unfilled dirt bbox (world)", xs.min() + wx0, ys.min() + wy0, xs.max() + wx0, ys.max() + wy0)
    left2 = refill(out, ~new & can & (dirt | rim), deep_grass)

    # Open grass rests: specks (flowers, pale or odd hued pixels) far from every edge.
    xo = hsv(out)
    oh, os_, ov = xo[..., 0] * 360, xo[..., 1], xo[..., 2]
    speck = ((oh < 55) | (oh >= 170) | (ov > 0.8) | (os_ < 0.18)) & ~new
    rest = (
        grass & ~new & (dist(new) > 9) & (dist(water) > 9)
        & (dist(~(grass | new)) > 6)
    )
    # Only lone specks: a dense patch of them is a feature of the ground (the brick patch).
    feature = dilate(blur(speck.astype(float), 3) > 0.25, 3)
    speck = dilate(speck & rest & ~feature, 1) & rest & ~feature
    refill(out, speck, deep_grass & ~dilate(speck, 1) & (dist(new) > 9))

    # Note 99 rule 5: a darker lip on the dirt side, then grass tips hanging over it.
    din = dist(~new, 4)
    lip1 = new & (din == 1)
    lip2 = new & (din == 2) & (noise(h, w, 3, 3) > -0.1)
    out[lip1] *= np.array([0.78, 0.74, 0.72])
    out[lip2] *= np.array([0.88, 0.85, 0.84])
    rng = np.random.default_rng(5)
    grass_edge = ~new & can & shift(new, -1, 0)  # grass with dirt just below
    ys, xs = np.nonzero(grass_edge)
    for yy, xx in zip(ys, xs):
        if rng.random() > 0.45:
            continue
        col = out[yy, xx] * (1.12 if rng.random() < 0.4 else 1.0)
        for k in range(1, 1 + rng.integers(1, 4)):
            if yy + k < h and new[yy + k, xx]:
                out[yy + k, xx] = np.clip(col * (1 - 0.06 * k), 0, 1)
    for sdx in (1, -1):  # side edges: short tips sideways
        side = ~new & can & shift(new, 0, -sdx)
        ys, xs = np.nonzero(side)
        for yy, xx in zip(ys, xs):
            if rng.random() < 0.3 and 0 <= xx + sdx < w and new[yy, xx + sdx]:
                out[yy, xx + sdx] = out[yy, xx]
    up = ~new & can & shift(new, 1, 0)  # grass with dirt above: tips point up
    ys, xs = np.nonzero(up)
    for yy, xx in zip(ys, xs):
        if rng.random() < 0.3 and yy - 1 >= 0 and new[yy - 1, xx]:
            out[yy - 1, xx] = out[yy, xx]

    # The main path reads lightest: lift it, settle the other earth a little.
    # A soft weight with a wandering rim, so no seam shows where the path meets other earth.
    wgt = np.clip(blur(path.astype(float), 5) * 1.6 + 0.25 * noise(h, w, 14, 6) - 0.3, 0, 1)
    wgt = (wgt * new * ~(box & ~on_path))[..., None]
    out = np.clip(out * (0.97 + 0.11 * wgt) + 0.015 * wgt, 0, 1)
    # the patch settles a step darker than the path
    out[new & box & ~on_path] *= 0.9

    # K6, the woods floor: the flat dark slab under the edge woods becomes our own grass,
    # shaded into woodland with a dappled fringe 1 to 3 tiles wide, pools of shade under
    # each tree and lighter patches between them.
    slab = (hue >= 55) & (hue < 170) & (val < 0.32)
    slab = blur(slab.astype(float), 3) > 0.5
    lab, sizes = components(slab)
    woods = slab & (sizes[lab] > 2000)
    floor = woods & ~new & ~built & ~water
    src = deep_grass & ~dilate(woods, 4) & ~speck
    refill(out, floor, src, max_tiles=9)
    sdw = dist(woods, 48) - dist(~woods, 48)  # > 0 outside the woods
    e = sdw + 14 * noise(h, w, 30, 11) + 5 * noise(h, w, 9, 12)
    shade = np.clip((8 - e) / 40, 0, 1)
    shade *= 0.72 + 0.4 * noise(h, w, 6, 13)  # dapple
    yy, xx = np.mgrid[0:h, 0:w]
    pools = np.zeros((h, w))
    for tx, ty, _ in compose.get("trees", []):
        px_, py_ = tx - wx0, ty + 2 - wy0
        pools = np.maximum(pools, 1 - ((xx - px_) / 20) ** 2 - ((yy - py_) / 9) ** 2)
    pools = np.clip(pools, 0, 1) * (shade > 0.15)
    light = np.clip(noise(h, w, 14, 14) - 0.35, 0, 1) * 1.5 * (1 - pools)
    dark = np.clip(0.62 * shade + 0.3 * pools - 0.3 * light * shade, 0, 0.8)
    dark = np.round(dark * 6) / 6  # a few steps, like a hand ramp
    zone = (grass | woods) & ~new & ~built & ~water
    dark *= zone
    out *= 1 - dark[..., None] * np.array([1.1, 0.95, 0.75])
    woods_zone = dilate(woods, 40)

    # The new ground into the full frame wherever the pixel is ground.
    same = (np.abs(full3 - ground3).sum(2) <= 0.02)
    same1 = same[oy : oy + 3 * h, ox : ox + 3 * w].reshape(h, 3, w, 3).all((1, 3))
    f[same1] = out[same1]

    def up3(small, big):
        res = big.copy()
        u = small.repeat(3, 0).repeat(3, 1)
        res[oy : oy + u.shape[0], ox : ox + u.shape[1]] = u
        return res

    full_new = up3(f, full3)
    # ground frame: pixels under standing things keep the old full frame's split
    ground_new = up3(out, ground3)
    ground_new[~same] = ground3[~same]
    full_new[~same] = full3[~same]
    # Built features grade as standing things: mark them different in the ground frame.
    built3 = np.zeros(same.shape, bool)
    built3[oy : oy + 3 * h, ox : ox + 3 * w] = built.repeat(3, 0).repeat(3, 1)
    split = ground_new.copy()
    split[built3] = 1 - full_new[built3]
    # Round 4: trees and their shadows apart from the other standing things.
    def magenta_mask(name):
        im = load(f"{d}/{name}")
        return (np.abs(im - np.array([1.0, 0, 1.0])).sum(2) > 0.05), im

    tree_on, tree_im = magenta_mask("trees.png")
    tree3 = tree_on & (np.abs(full_new - tree_im).sum(2) < 0.03)
    shad_on, _ = magenta_mask("shadows.png")
    shad3 = shad_on & ~same & ~tree3
    # Shadow ovals become ground darkened like the woods floor pools, graded as ground.
    vf = mock_grade.rgb2hsv(full_new)[..., 2]
    vg = mock_grade.rgb2hsv(ground_new)[..., 2]
    k = np.clip((1 - vf / np.maximum(vg, 1e-3)) * 1.3, 0, 0.5)[..., None]
    pooled = ground_new * (1 - k * np.array([1.1, 0.95, 0.75]))
    # On dirt the shadow steps down the dirt's own ramp after the grade (note 99 rule 6).
    gh = mock_grade.rgb2hsv(ground_new)[..., 0] * 360
    shad_dirt = shad3 & (gh > 15) & (gh < 55)
    shad_g = shad3 & ~shad_dirt
    full_new[shad_g] = pooled[shad_g]
    split[shad_g] = pooled[shad_g]
    full_new[shad_dirt] = ground_new[shad_dirt]
    split[shad_dirt] = ground_new[shad_dirt]
    graded = mock_grade.grade(full_new, split)
    # Shadow on dirt: two tones down, red-brown, at the centre; one at a dithered rim.
    yy3, xx3 = np.mgrid[0 : same.shape[0], 0 : same.shape[1]]
    cell = ((yy3 - oy) // 3 + (xx3 - ox) // 3) % 2 == 0
    kk = k[..., 0]
    tones = np.where(kk > 0.3, 2, np.where((kk > 0.12) | ((kk > 0.04) & cell), 1, 0))
    step = np.array([0.8, 0.71, 0.66])
    for t in (1, 2):
        m = shad_dirt & (tones == t)
        graded[m] = graded[m] * step**t
    std = graded.copy()  # the woods floor reference below reads this, as in round 3
    graded[tree3] = tree_grade(full_new[tree3][None])[0]
    # ...then their own tone: a little darker with more contrast than today, hue kept.
    graded[built3] = np.clip((full_new[built3] - 0.5) * 1.25 + 0.46, 0, 1)
    # K6: the woods floor is never darker than the deepest tree shade elsewhere (the west
    # stand's standing pixels, 25th percentile of value: under the outlines, in the shade).
    gv = mock_grade.rgb2hsv(graded)[..., 2]
    sv = mock_grade.rgb2hsv(std)[..., 2]
    stand = np.zeros(same.shape, bool)
    stand[(140 - int(view[1])) * 3 : (300 - int(view[1])) * 3, (660 - int(view[0])) * 3 : (870 - int(view[0])) * 3] = True
    ref = np.percentile(sv[stand & ~same], 25)
    wz3 = np.zeros(same.shape, bool)
    wz3[oy : oy + 3 * h, ox : ox + 3 * w] = woods_zone.repeat(3, 0).repeat(3, 1)
    low = wz3 & same & ~built3 & (gv < ref)
    graded[low] *= (ref / np.maximum(gv[low], 1e-3))[:, None]
    print(f"woods floor: {int(woods.sum())} px, shade floor value {ref:.2f}, lifted {int(low.sum())} px")
    Image.fromarray((built * 255).astype(np.uint8)).save(f"{d}/built-1x.png")

    os.makedirs(REVIEW, exist_ok=True)
    img = Image.fromarray((np.clip(graded, 0, 1) * 255).astype(np.uint8))
    img.save(f"{REVIEW}/keyframe-farm-yard.png")
    img.convert("L").save(f"{REVIEW}/keyframe-farm-yard-values.png")
    t = Image.fromarray((today * 255).astype(np.uint8))
    hw = (t.width // 2, t.height // 2)
    ba = Image.new("RGB", (hw[0], hw[1] * 2))
    ba.paste(t.resize(hw, Image.LANCZOS), (0, 0))
    ba.paste(img.resize(hw, Image.LANCZOS), (0, hw[1]))
    ba.save(f"{REVIEW}/keyframe-farm-yard-before-after.png")
    east = Image.new("RGB", (450, 2 * t.height))
    east.paste(t.crop((1600, 0, 2050, t.height)), (0, 0))
    east.paste(img.crop((1600, 0, 2050, t.height)), (0, t.height))
    east.save(f"{REVIEW}/keyframe-farm-yard-east.png")
    side = Image.new("RGB", (900, t.height))
    side.paste(t.crop((1600, 0, 2050, t.height)), (0, 0))
    side.paste(img.crop((1600, 0, 2050, t.height)), (450, 0))
    side.save(f"{REVIEW}/keyframe-farm-yard-east-side.png")
    Image.fromarray((out * 255).astype(np.uint8)).save(f"{d}/ground-1x-new.png")
    print(f"grid offset {ox},{oy}; unfilled {int(left1.sum())}+{int(left2.sum())} px; "
          f"longest straight edge {longest_straight(dirt, grass)} px before, "
          f"{longest_straight(new, can & ~new)} px after (4 tiles = 64)")
    print("today:    ", mock_grade.stats(today))
    print("key frame:", mock_grade.stats(graded))
    for name, im in (("today", today), ("key frame", graded)):
        cv = mock_grade.rgb2hsv(im)[..., 2][tree3]
        p5, p50, p95 = np.percentile(cv, [5, 50, 95])
        print(f"canopy {name}: value p5 {p5:.2f}, p50 {p50:.2f}, p95 {p95:.2f}, over 0.6 {100 * (cv > 0.6).mean():.0f}%")


if __name__ == "__main__":
    main()

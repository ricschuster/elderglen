"""ID6 (note 115): a gentle flicker on the two lamp posts and the gourd lantern.

Owner ruling (2026-12-10): slower and smaller than the batch 1 fire, 3 or 4 frames, only the core
and the glow changing a little; the lightning rod gets no loop. These lights burn all the time, so
the loops always play. Frame 0 is the approved ID5 still from `hand_id5.py`; every other frame is
typed by hand as whole cell rows that replace the still's rows, as in `hand_id4.py`. The script
asserts per frame: only light pixels change (lamp glass and flame `f g h Y @`, the gourd's face
`y Y @`) and they stay light, so the glass and the face never change shape; the lamp flame (`Y @`)
stays one connected mass; no frame repeats; frame 0 equals the still. No sparks.

    python3 art-source/decor/hand_id6.py [--export] [--review]

`--export` writes the one combined light export, the four ID4 fire loops unchanged followed by
these three, then the ID8c lanterns: `art/placed/placed-decor-working.png` and `.json` and
`src/content/decor-loops.json`
(`hand_id4.py --export` writes the same). `--review` writes `art-source/build/review/id6-glow.gif`
(the three at 4x beside the player and the campfire at real timing, and a 1x strip on grass) and
`art-source/build/review/id6-glow-frames.png` (every frame at 8x, one row per piece).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id4 as h4  # noqa: E402
import hand_id5 as h5  # noqa: E402

dt, hk, px, rs, w = h4.dt, h4.hk, h4.px, h4.rs, h4.w
GIF = os.path.join(dt.ROOT, "art-source", "build", "review", "id6-glow.gif")
FRAMES_PNG = os.path.join(dt.ROOT, "art-source", "build", "review", "id6-glow-frames.png")

LAMP_LIGHT = set("fghY@")
LAMP_FLAME = set("Y@")
FACE = set("yY@")

# Frames 1.. as {cell row: row}. Frame 0 is the still from hand_id5.
WOOD = [
    {  # 1 the flame's tip sways upright, a pixel left
        7: "...O4OfYggO3O...",
    },
    {  # 2 it dips a row; the glass dims a step round the core
        7: "...O4OfggfO3O...",
        9: "...O4Og@YgO2O...",
        10: "...O4OfghfO2O...",
    },
    {  # 3 the core slides right, the glass above the tip warms a step
        6: "...OHOfghfO3O...",
        9: "...O4OgY@hO2O...",
    },
]

IRON = [
    {  # 1 the tip sways upright, a pixel left
        7: "...OaghYggfkO...",
    },
    {  # 2 the core slides right, the glass left of the flame dims a step
        8: "...OaggYYhfkO...",
        9: "....OahY@gkO....",
    },
]

GOURD = [
    {  # 1 the core shifts left in the mouth, the right of the smile dims
        28: "OgggyY@@YYyyqqqO",
    },
    {  # 2 a dim breath: the core shrinks to one pixel right, the eyes dim a step
        24: "OGGyyyggggyyyqqO",
        28: "OgggyYYY@YYyqqqO",
    },
    {  # 3 a bright breath: the core spreads right across the mouth
        28: "OgggyYY@@@YyqqqO",
    },
]

# id: (still name in hand_id5, frame edits, play order, ms per played frame, sparks).
# Slower than the fire (180 to 320 ms against about 105 to 210), uneven, and each piece has its
# own order and loop length, so placed lights never breathe in step even before the tile phase.
PIECES = {
    "wood-lamp-post": ("light-wood-lamp-post", WOOD, [0, 1, 2, 0, 3],
                       [300, 220, 260, 240, 200], None),
    "iron-lamp-post": ("light-iron-lamp-post", IRON, [0, 1, 0, 2],
                       [280, 200, 240, 300], None),
    "gourd-lantern": ("light-gourd-lantern", GOURD, [0, 1, 0, 3, 0, 2],
                      [260, 200, 300, 180, 240, 220], None),
}


def still_grid(name):
    rows, _ = h5.PIECES[name]
    return ["." * dt.W] * (dt.H - len(rows)) + rows


def flame_connected(grid, chars):
    cells = {(x, y) for y, r in enumerate(grid) for x, c in enumerate(r) if c in chars}
    if not cells:
        return True
    seen, stack = set(), [next(iter(cells))]
    while stack:
        p = stack.pop()
        if p in seen:
            continue
        seen.add(p)
        x, y = p
        stack += [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                  if (x + dx, y + dy) in cells]
    return seen == cells


def frames_of(pid):
    name, edits, order, durs, _ = PIECES[pid]
    still = still_grid(name)
    lamp = pid != "gourd-lantern"
    light = LAMP_LIGHT if lamp else FACE
    out = [still]
    for i, e in enumerate(edits, 1):
        g = list(still)
        for y, row in e.items():
            assert len(row) == dt.W, (pid, i, y, row)
            g[y] = row
        changed = 0
        for y in range(dt.H):
            for x in range(dt.W):
                a, b = still[y][x], g[y][x]
                if a != b:
                    assert a in light and b in light, (pid, i, y, x, a, b)
                    changed += 1
        assert changed <= 4, (pid, i, "more than a little changes", changed)
        assert "@" in "".join(g), (pid, i, "the core is gone")
        if lamp:
            assert flame_connected(g, LAMP_FLAME), (pid, i, "a flame pixel floats")
        assert g not in out, (pid, i, "repeats a frame")
        out.append(g)
    assert 3 <= len(out) <= 4, pid
    assert len(order) == len(durs) and sorted(set(order)) == list(range(len(out))), pid
    assert all(order[k] != order[(k + 1) % len(order)] for k in range(len(order))), pid
    assert all(180 <= d <= 320 for d in durs) and len(set(durs)) > 2, pid
    return out


def built():
    loops = [sum(p[3]) for p in PIECES.values()]
    orders = [tuple(p[2]) for p in PIECES.values()]
    assert len(set(loops)) == len(loops) and len(set(orders)) == len(orders), "pieces in step"
    out = {}
    for pid, (name, *_rest) in PIECES.items():
        _, key = h5.PIECES[name]
        fr = [h4.h3.build(g, key) for g in frames_of(pid)]
        assert np.array_equal(fr[0], h4.h3.build(h5.PIECES[name][0], key)), pid  # still
        out[pid] = fr
    return out


def loop_table(b):
    return {pid: dict(frames=len(fr), order=PIECES[pid][2], durs=PIECES[pid][3],
                      cellWidth=dt.W, particles=None) for pid, fr in b.items()}


def export_all(pal):
    """The one light export: the ID4 fire loops first (unchanged), these three, then ID8c's two."""
    import hand_id8c  # the batch 4 lanterns (ID8c) join the same export

    fire, glow, more = h4.built(), built(), hand_id8c.built()
    h4.export({**fire, **glow, **more},
              {**h4.loop_table(fire, pal), **loop_table(glow), **hand_id8c.loop_table(more)})


def loop_ms(pid):
    return sum(PIECES[pid][3])


def frame_at(fr, pid, local):
    t = local % loop_ms(pid)
    _, _, order, durs, _ = PIECES[pid]
    for i, d in zip(order, durs):
        if t < d:
            return fr[i]
        t -= d
    return fr[order[-1]]


def frames_png(b, pal):
    k, gap = 8, 16
    light = (224, 218, 200, 255)
    per = max(len(f) for f in b.values())
    out = Image.new("RGBA", (gap + per * (dt.W * k + gap), gap + len(b) * (dt.H * k + gap)),
                    (60, 60, 60, 255))
    for r, fr in enumerate(b.values()):
        for i, a in enumerate(fr):
            x, y = gap + i * (dt.W * k + gap), gap + r * (dt.H * k + gap)
            out.paste(Image.new("RGBA", (dt.W * k, dt.H * k), light), (x, y))
            out.alpha_composite(w.rgba(a, pal, k), (x, y))
    out.save(FRAMES_PNG)


TILES = {"wood-lamp-post": (7, 5), "iron-lamp-post": (8, 5), "gourd-lantern": (9, 5)}
GIF_MS, TICK = 4200, 20


def phase_speed(tile, loop):
    hsh = w.tile_hash(*tile)
    return hsh % loop, 0.9 + 0.2 * ((hsh >> 8) & 0xFF) / 255


def review_gif(b, pal):
    big, small = 4, 1
    light, grass = (224, 218, 200, 255), (120, 140, 70, 255)
    player = hk.player()
    fire = h4.built()["campfire"]
    fire_spec = h4.spark_spec("campfire", pal)
    gap = 8 * big
    w4 = gap + 5 * (dt.W * big + gap)
    h4_ = 40 * big
    strip_h = 48
    frames, durs = [], []
    for t in range(0, GIF_MS, TICK):
        out = Image.new("RGBA", (w4, h4_ + strip_h), light)
        d = ImageDraw.Draw(out)
        d.rectangle((0, h4_, w4, h4_ + strip_h), fill=grass)
        for k, ground in [(big, h4_ - 2 * big), (small, h4_ + strip_h - 6)]:
            x = gap if k == big else 8
            step = dt.W * k + (gap if k == big else 8)
            pl = player.resize((player.width * k, player.height * k), Image.NEAREST)
            rs.under(out, x + pl.width // 2, ground, rs.figure_size(), "grass", k)
            out.alpha_composite(pl, (x, ground - pl.height))
            x += step
            ph, sp = phase_speed(h4.TILES["campfire"], h4.loop_ms("campfire"))
            local = ph + t * sp
            rs.under(out, x + dt.W * k // 2, ground, rs.prop_size(16), "grass", k)
            out.alpha_composite(w.rgba(h4.frame_at(fire, "campfire", local), pal, k),
                                (x, ground - dt.H * k))
            h4.sparks(d, fire_spec, local, x, ground - dt.H * k, k)
            x += step
            for pid, fr in b.items():
                ph, sp = phase_speed(TILES[pid], loop_ms(pid))
                rs.under(out, x + dt.W * k // 2, ground, rs.prop_size(16), "grass", k)
                out.alpha_composite(w.rgba(frame_at(fr, pid, ph + t * sp), pal, k),
                                    (x, ground - dt.H * k))
                x += step
        w.add_frame(frames, durs, out, TICK)
    w.save_gif(frames, durs, GIF)
    return len(frames)


def main():
    pal = px.variant_palette("home")
    b = built()
    for pid, fr in b.items():
        print(pid, len(fr), "frames, loop", loop_ms(pid), "ms")
    if "--export" in sys.argv:
        export_all(pal)
    if "--review" in sys.argv:
        os.makedirs(os.path.dirname(GIF), exist_ok=True)
        frames_png(b, pal)
        print("review", FRAMES_PNG)
        print("review", GIF, review_gif(b, pal), "gif frames")


if __name__ == "__main__":
    main()

"""ID8c (note 115): a gentle flicker on the keepsake lantern and the hollow lantern.

Owner ruling (2026-12-10): the two batch 4 lanterns "need some light/flicker", in the ID6 way.
Frame 0 is the approved ID8 still from `hand_id8.py`; every other frame is typed by hand as whole
cell rows that replace the still's rows, as in `hand_id6.py`. The script asserts per frame: only
light pixels change and they stay light (keepsake paper and glow `f g h Y @`, hollow cut outs
`y Y @`), so the paper and the moon and star never change shape; at most 4 pixels; the core never
vanishes (the hollow lantern keeps a core in the moon and in the star); no frame repeats; frame 0
equals the still; 180 to 320 ms; no two light loops share an order or a loop length. No sparks.

ID8e (2026-12-10): the hollow lantern's flicker did not read, so it now breathes like the gourd
(`hand_id6.breath` and `check_breaths`, 120 to 320 ms, no pixel cap). The keepsake is unchanged.

    python3 art-source/decor/hand_id8c.py [--export] [--review]

`--export` writes the one combined light export (`hand_id6.export_all`: the four fire loops, the
three ID6 loops, then these two). `--review` writes (since ID8e)
`art-source/build/review/id8e-glow.gif` (the three lanterns at 4x beside the player at real timing,
and a 1x strip on grass) and `art-source/build/review/id8e-glow-frames.png` (every frame at 8x, one
row per lantern), and prints each lantern's mean light brightness per played frame and its swing.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id4 as h4  # noqa: E402
import hand_id6 as h6  # noqa: E402
import hand_id8 as h8  # noqa: E402

dt, hk, px, rs, w = h4.dt, h4.hk, h4.px, h4.rs, h4.w
GIF = os.path.join(dt.ROOT, "art-source", "build", "review", "id8e-glow.gif")
FRAMES_PNG = os.path.join(dt.ROOT, "art-source", "build", "review", "id8e-glow-frames.png")

PAPER = set("fghY@")
CUTS = set("yY@")

# Frames 1.. as {cell row: row}. Frame 0 is the still from hand_id8 (cell row = grid row + 12).
KEEPSAKE = [
    {  # 1 a bright breath: the ribs warm a step either side of the glow
        20: "..fghYhgf.O43O..",
        22: "..fghYhgf.O43O..",
    },
    {  # 2 a dim breath: the glow's left arm and its foot cool to paper
        21: "..fhh@Yhf.O4mO..",
        22: "..fgggggf.O43O..",
    },
    {  # 3 the core rises a pixel, the flame inside lifting
        20: "..fgg@ggf.O43O..",
        21: "..fhYYYhf.O4mO..",
    },
]

# ID8e: the hollow lantern breathes as the gourd does (hand_id6.breath): on some frames every cut
# out pixel steps along h6.RAMP together, so both shapes swell and fade.
B = h6.breath
HOLLOW = [
    B({  # 1 the moon's tips warm, the star's core spreads right
        21: "...OHhYYhhmnO...",
        24: "...OHhYYhhmnO...",
        26: "...OHhhmY@@nO...",
    }),
    B(by=1),  # 2 a bright swell: the edges to glow, the glow to core
    B(by=-1),  # 3 a dim breath: every cut out pixel a step down, the cores to glow
    B(by=-2, core=-1),  # 4 guttering: the cut outs to the dim step, the cores still glowing
    B({  # 5 the moon's core slides down a pixel, the star's top arm brightens
        22: "...OHYYmhhmnO...",
        23: "...OHY@mhhmnO...",
        25: "...OHhhmhYmnO...",
    }),
    B({  # 6 the moon dims a step while the star holds (the light leans down)
        21: "...OHheYhhmnO...",
        22: "...OHy@mhhmnO...",
        23: "...OHyYmhhmnO...",
        24: "...OHheehhmnO...",
    }),
]

# id: (still name in hand_id8, frame edits, light characters, play order, ms per played frame).
# Slow and uneven like ID6; orders and loop lengths differ from every other light loop.
PIECES = {
    "keepsake-lantern": ("farmdecor-keepsake-lantern", KEEPSAKE, PAPER, [0, 2, 0, 1, 3],
                         [280, 240, 200, 300, 250]),
    "hollow-lantern": ("farmdecor-hollow-lantern", HOLLOW, CUTS,
                       [0, 1, 2, 0, 6, 3, 4, 3, 0, 5, 0, 2, 1, 0, 3],
                       [250, 170, 210, 190, 230, 150, 140, 170, 260, 200, 180, 160, 220, 300, 140]),
}


def still_grid(name):
    rows, _ = h8.PIECES[name]
    return ["." * dt.W] * (dt.H - len(rows)) + rows


def frames_of(pid):
    name, edits, light, order, durs = PIECES[pid]
    still = still_grid(name)
    assert len(order) == len(durs) and sorted(set(order)) == list(range(len(edits) + 1)), pid
    assert all(order[k] != order[(k + 1) % len(order)] for k in range(len(order))), pid
    if pid == "hollow-lantern":  # ID8e: breathes (h6.check_breaths, no pixel cap)
        out = [still] + [h6.breathe(still, e) for e in edits]
        # the moon (rows 21 to 24) and the star (25 to 27) each keep a core
        h6.check_breaths(pid, still, out, order, [(21, 25), (25, 28)])
        assert all(120 <= d <= 320 for d in durs) and len(set(durs)) > 2, pid
        return out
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
        assert g not in out, (pid, i, "repeats a frame")
        out.append(g)
    assert 3 <= len(out) <= 4, pid
    assert all(180 <= d <= 320 for d in durs) and len(set(durs)) > 2, pid
    return out


def built():
    others = list(h4.PIECES.values()) + list(h6.PIECES.values())
    loops = [sum(p[3]) for p in others] + [sum(p[4]) for p in PIECES.values()]
    orders = [tuple(p[2]) for p in others] + [tuple(p[3]) for p in PIECES.values()]
    assert len(set(loops)) == len(loops) and len(set(orders)) == len(orders), "lights in step"
    out = {}
    for pid, (name, *_rest) in PIECES.items():
        rows, key = h8.PIECES[name]
        key = dict(key, e=h6.DIM)  # ID8e's dim step; only breathing frames use it
        fr = [h4.h3.build(g, key) for g in frames_of(pid)]
        assert np.array_equal(fr[0], h4.h3.build(rows, key)), pid  # frame 0 is the still
        out[pid] = fr
    return out


def loop_table(b):
    return {pid: dict(frames=len(fr), order=PIECES[pid][3], durs=PIECES[pid][4],
                      cellWidth=dt.W, particles=None) for pid, fr in b.items()}


def loop_ms(pid):
    return sum(PIECES[pid][4])


def frame_at(fr, pid, local):
    t = local % loop_ms(pid)
    _, _, _, order, durs = PIECES[pid]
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


TILES = {"keepsake-lantern": (10, 5), "hollow-lantern": (11, 5)}
GIF_MS, TICK = 6000, 20


def swing(b, pal):
    """ID8e: the mean brightness (luma, 0 to 255) of each lantern's light area per frame, in play
    order, and its swing (brightest frame less dimmest). The light area is every pixel that is a
    light step in the still."""
    pal = np.array(pal, float)
    luma = pal @ np.array([0.299, 0.587, 0.114])
    lit = [h4.dt.I(*k) for k in [h6.DIM, ("wall", 5), ("bloom", 2), ("gold", 4)]]
    for pid, fr in b.items():
        mask = np.isin(fr[0], lit)
        order = h6.PIECES[pid][2] if pid in h6.PIECES else PIECES[pid][3]
        means = [float(luma[f[mask]].mean()) for f in fr]
        print(pid, int(mask.sum()), "light px, mean per played frame",
              [round(means[i]) for i in order], "swing", round(max(means) - min(means), 1))


def review_gif(b, pal):
    big, small = 4, 1
    light, grass = (224, 218, 200, 255), (120, 140, 70, 255)
    player = hk.player()
    gourd = h6.built()["gourd-lantern"]
    gap = 8 * big
    w4 = gap + 4 * (dt.W * big + gap)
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
            ph, sp = h6.phase_speed(h6.TILES["gourd-lantern"], h6.loop_ms("gourd-lantern"))
            rs.under(out, x + dt.W * k // 2, ground, rs.prop_size(16), "grass", k)
            out.alpha_composite(w.rgba(h6.frame_at(gourd, "gourd-lantern", ph + t * sp), pal, k),
                                (x, ground - dt.H * k))
            x += step
            for pid, fr in b.items():
                ph, sp = h6.phase_speed(TILES[pid], loop_ms(pid))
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
        h6.export_all(pal)
    if "--review" in sys.argv:
        os.makedirs(os.path.dirname(GIF), exist_ok=True)
        frames_png({"gourd-lantern": h6.built()["gourd-lantern"], **b}, pal)
        print("review", FRAMES_PNG)
        swing({"gourd-lantern": h6.built()["gourd-lantern"], **b}, pal)
        print("review", GIF, review_gif(b, pal), "gif frames")


if __name__ == "__main__":
    main()

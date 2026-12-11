"""ID8g (note 115): a candle flame in each of the five lamps and lanterns, the review.

Owner ruling (2026-12-10): the fire loops read well because the flame itself moves. The wood and
iron lamp posts, the gourd lantern, the keepsake lantern and the hollow lantern now show a small
candle flame through each opening (the lamp glass, the gourd's open smile, the keepsake's paper,
the hollow lantern's moon), moving like the torch flame (the tip sways and licks up, the body
leans) with the ID8f dips kept. The stills are in `hand_id5.py` and `hand_id8.py`; the frames and
their asserts (`hand_id6.check_flame`) in `hand_id6.py` and `hand_id8c.py`, which also write the
one light export.

    python3 art-source/decor/hand_id8g.py [--export]

Writes `art-source/build/review/id8g-flames.gif` (the player and the five at 4x on a light floor,
then the torch to compare, each on its own tile phase at true timing, a 1x strip on grass, 10 s)
and `art-source/build/review/id8g-flames-frames.png` (every frame at 8x, one row per piece, the
torch last). Prints each piece's mean light brightness per played frame. `--export` writes the
light export (`hand_id6.export_all`).
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id4 as h4  # noqa: E402
import hand_id6 as h6  # noqa: E402
import hand_id8c as h8c  # noqa: E402

dt, hk, px, rs, w = h4.dt, h4.hk, h4.px, h4.rs, h4.w
GIF = os.path.join(dt.ROOT, "art-source", "build", "review", "id8g-flames.gif")
FRAMES_PNG = os.path.join(dt.ROOT, "art-source", "build", "review", "id8g-flames-frames.png")
GIF_MS, TICK = 10000, 20


def pieces():
    """(pid, frames, frame_at, loop_ms, tile) for the five and then the torch."""
    out = []
    for mod in (h6, h8c):
        for pid, fr in mod.built().items():
            out.append((pid, fr, mod.frame_at, mod.loop_ms(pid), mod.TILES[pid]))
    out.append(("torch", h4.built()["torch"], h4.frame_at, h4.loop_ms("torch"), h4.TILES["torch"]))
    return out


def frames_png(ps, pal):
    k, gap = 8, 16
    light = (224, 218, 200, 255)
    per = max(len(p[1]) for p in ps)
    out = Image.new("RGBA", (gap + per * (dt.W * k + gap), gap + len(ps) * (dt.H * k + gap)),
                    (60, 60, 60, 255))
    for r, (_, fr, *_rest) in enumerate(ps):
        for i, a in enumerate(fr):
            x, y = gap + i * (dt.W * k + gap), gap + r * (dt.H * k + gap)
            out.paste(Image.new("RGBA", (dt.W * k, dt.H * k), light), (x, y))
            out.alpha_composite(w.rgba(a, pal, k), (x, y))
    out.save(FRAMES_PNG)


def review_gif(ps, pal):
    big, small = 4, 1
    light, grass = (224, 218, 200, 255), (120, 140, 70, 255)
    player = hk.player()
    gap = 8 * big
    w4 = gap + (len(ps) + 1) * (dt.W * big + gap)
    h4_ = 40 * big
    strip_h = 48
    frames, durs = [], []
    for t in range(0, GIF_MS, TICK):
        out = Image.new("RGBA", (w4, h4_ + strip_h), light)
        out.paste(grass, (0, h4_, w4, h4_ + strip_h))
        for k, ground in [(big, h4_ - 2 * big), (small, h4_ + strip_h - 6)]:
            x = gap if k == big else 8
            step = dt.W * k + (gap if k == big else 8)
            pl = player.resize((player.width * k, player.height * k), Image.NEAREST)
            rs.under(out, x + pl.width // 2, ground, rs.figure_size(), "grass", k)
            out.alpha_composite(pl, (x, ground - pl.height))
            x += step
            for pid, fr, frame_at, loop, tile in ps:
                ph, sp = h6.phase_speed(tile, loop)
                rs.under(out, x + dt.W * k // 2, ground, rs.prop_size(16), "grass", k)
                out.alpha_composite(w.rgba(frame_at(fr, pid, ph + t * sp), pal, k),
                                    (x, ground - dt.H * k))
                x += step
        w.add_frame(frames, durs, out, TICK)
    w.save_gif(frames, durs, GIF)
    return len(frames)


def brightness(ps, pal):
    """Mean luma (0 to 255) of each piece's opening (its ramp pixels in the still) per frame."""
    luma = np.array(pal, float)[:, :3] @ np.array([0.299, 0.587, 0.114])
    flames = {**h6.FLAMES, **h8c.FLAMES}
    for pid, fr, *_ in ps[:-1]:
        ramp = flames[pid][0]
        still = (h6.frames_of if pid in h6.PIECES else h8c.frames_of)(pid)[0]
        mask = np.array([[c in ramp for c in r] for r in still])
        means = [round(float(luma[f[mask]].mean())) for f in fr]
        print(pid, int(mask.sum()), "opening px, mean per frame", means)


def review(pal):
    ps = pieces()
    os.makedirs(os.path.dirname(GIF), exist_ok=True)
    frames_png(ps, pal)
    print("review", FRAMES_PNG)
    brightness(ps, pal)
    print("review", GIF, review_gif(ps, pal), "gif frames")


def main():
    pal = px.variant_palette("home")
    if "--export" in sys.argv:
        h6.export_all(pal)
    review(pal)


if __name__ == "__main__":
    main()

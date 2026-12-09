"""IR15b2 hand pass (note 115): palette index edits on the 17 person-height machines drawn by
draw_machines_tall.py. Named (ramp, step) values at named (x, y) pixels of the PNGs in
art-source/placed-machines/tall/ (None clears), then the 17 cells pasted into
art/placed/placed-machines-tall.png (index 0 transparent).

It starts from a fresh draw (draw_machines_tall.build()), so a rerun gives the same result; it
refuses once draw_machines_tall.FROZEN is set (the PNGs are then the source, edited with px).

    python3 art-source/placed-machines/redraw/hand_ir15b2.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_machines_tall as dt  # noqa: E402

I, px = dt.I, dt.px


def row(y, x0, x1):
    return [(x, y) for x in range(x0, x1 + 1)]


def grid(x0, y0, rows, key):
    """A hand map as edits: '.' keeps the pixel, each letter a (ramp, step) or None."""
    out = []
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch != ".":
                out.append((key[ch], [(x0 + dx, y0 + dy)]))
    return out


SOIL = {"O": ("soil", 0), "a": ("soil", 4), "b": ("soil", 3), "c": ("soil", 2),
        "W": ("linen", 0), "p": ("linen", 2), "P": ("linen", 3), "-": None}

HAND = {
    # the roof's shaded right slope loses the rim light pixels (pillowing); the shine moves onto
    # the lit slope; the blue wing beside the bee was a stray
    "machine-bee-house": [(("fruit", 2), [(9, 11), (10, 12), (12, 15)]), (("fruit", 0), [(6, 10)]),
                          (("cream", 4), [(6, 11)]), (None, [(14, 18)])],
    # the rim's top edge gets its outline back; the tub's top right corner closes
    "machine-dye-vat": [(("hair", 0), row(13, 5, 8) + row(13, 11, 13) + [(14, 14)])],
    # the hopper's lit rim gets an outline above it; the shine onto the rim
    "machine-geode-crusher": [(("silver", 0), row(3, 1, 4) + row(3, 11, 14)),
                              (("cream", 4), [(2, 4)]), (("silver", 1), [(2, 5)])],
    # the recycler's rolled rim: outlined above and at the ends, the shine on the lit rim
    "machine-recycler": [(("silver", 0), row(7, 2, 13) + [(1, 8), (14, 8), (2, 10), (13, 10)]),
                         (("silver", 0), [(1, 9), (14, 9)]), (("silver", 1), [(3, 9)]),
                         (("cream", 4), [(3, 8)])],
    # the lid knob: lit and shaded instead of a dark 2 px stub
    "machine-mayonnaise-machine": [(("silver", 0), [(5, 7), (8, 7)]), (("silver", 5), [(6, 7)]),
                                   (("silver", 3), [(7, 7)]), (("sage", 0), [(5, 8), (8, 8)]),
                                   (("sage", 4), [(6, 8)]), (("sage", 3), [(7, 8)])],
    # the worm bin: a real soil heap over the crate and a bigger worm on it
    "machine-worm-bin": [(("hair", 5), row(19, 7, 9)), (None, [(2, 17)])] + grid(1, 14, [
        "...WW.........",
        "..WPpW.OOOO...",
        "..WpPWOabbbOO.",
        "..OWpPWWbbccO.",
        ".OaaWPppWbcccO",
    ], SOIL),
}


def main():
    if dt.FROZEN:
        sys.exit("draw_machines_tall.py is FROZEN: the 17 PNGs are the source; edit them with px")
    built = dt.build()
    for name, edits in HAND.items():
        a = built[name]
        for val, pts in edits:
            for x, y in pts:
                a[y, x] = 0 if val is None else I(*val)
    os.makedirs(dt.OUT, exist_ok=True)
    for n, a in built.items():
        px.write_indexed(a, os.path.join(dt.OUT, n + ".png"))
    dt.paste(built)
    print("hand fixed", len(HAND), "machines; pasted all", len(built), "into placed-machines-tall.png")


if __name__ == "__main__":
    main()

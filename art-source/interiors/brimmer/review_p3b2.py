"""P3b2 (note 136): the 13 shape passed signature pieces, before (P3a commit) and after at 4x on warm
plaster with the game ground shadow, a human and a Brimmer for size. Writes
`art-source/build/review/p3b2-before-after.png`.

    python3 art-source/interiors/brimmer/review_p3b2.py
"""
import io
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402
import review_shadow as rs  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "review", "p3b2-before-after.png")
P3A = "765f1e76"
NAMES = ["diner-table-l", "diner-table-r", "diner-bench-0", "diner-bench-1", "sketch-desk", "settle",
         "kitchen-table", "trestle-table", "turned-chair", "staging-bench-0", "staging-bench-1", "window-seat",
         "floor-cushion"]
Z, W = 4, 1500


def before(n):
    rel = os.path.relpath(os.path.join(HERE, n + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{P3A}:{rel}"], cwd=ROOT, check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(data)).convert("RGBA")


def set_table(out, x, y0):
    """The two diner halves as one table, a bench above and a bench below (the way the set is laid)."""
    g = lambda n: Image.open(os.path.join(HERE, n + ".png")).convert("RGBA")  # noqa: E731
    tl, tr, b0, b1 = g("diner-table-l"), g("diner-table-r"), g("diner-bench-0"), g("diner-bench-1")
    big = lambda im: im.resize((im.width * Z, im.height * Z), Image.NEAREST)  # noqa: E731
    for im, cx, oy in ((b1, 0, 0), (b0, 64, 0), (tl, 0, 12), (tr, 64, 12), (b0, 0, 40), (b1, 64, 40)):
        out.alpha_composite(big(im), (x + 8 + cx * Z, y0 + 8 + oy * Z))


def main():
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-curls-short-front"])
    rows_in = []
    for n in NAMES:
        rows_in.append((n, before(n), Image.open(os.path.join(HERE, n + ".png")).convert("RGBA")))
    # two pieces a row: each as a before, after pair, the first row carrying the two figures
    items = []
    for n, b, a in rows_in:
        items += [(n, b), (n, a)]
    rows, cur, cw = [(None, human), (None, brim)], [], 20
    rows = [rows]
    cur = []
    cw = 20
    for it in items:
        iw = it[1].width * Z + 16
        if cw + iw > W - 20:
            rows.append(cur)
            cur, cw = [], 20
        cur.append(it)
        cw += iw
    rows.append(cur)
    rows.append([("set", None)])
    rh = 48 * Z + 30
    rh_last = 60 * Z + 20
    out = Image.new("RGBA", (W, rh * (len(rows) - 1) + rh_last), (214, 190, 156, 255))
    for r, row in enumerate(rows):
        x, gy = 20, r * rh + 48 * Z + 14
        for n, im in row:
            if n == "set":
                set_table(out, x, r * rh)
                continue
            size = rs.figure_size() if n is None else rs.prop_size(im.width)
            rs.under(out, x + im.width * Z / 2, gy, tuple(v * Z for v in size), "dirt", 1)
            out.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (x, gy - im.height * Z))
            x += im.width * Z + 16
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}: {len(NAMES)} pieces before and after + human + Brimmer")


if __name__ == "__main__":
    main()

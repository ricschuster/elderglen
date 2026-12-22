"""N8 (note 142): Maren's room, Marl's tent and Thalwen's cottage before and after their review round.

    python3 art-source/interiors/review_n8.py

The rooms by day and by night in the game (the pictures `n3g-n6b-ingame.png` and `n5a-elf-ingame.png` of the first
drawing, `n8-ingame.png` of this one) at 1.5x and by day at 1x, then every changed piece at 8x, before left of after;
before is commit 4d4de92a, read from git. Writes `art-source/build/review/n8-rooms.png`.
"""
import io
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
OUT = os.path.join(ROOT, "art-source", "build", "review")
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

REV, INK, GROUND = "4d4de92a", (233, 225, 205), (138, 120, 112, 255)
PAL = [tuple(int(v) for v in c[:3]) for c in px.variant_palette("home")]
# room: the first picture and its day and night corners, the size at 3x, its row in n8-ingame.png
ROOMS = {"mine-room": ("n3g-n6b-ingame.png", (16, 22), (704, 22), (672, 720), 0),
         "quarry-tent": ("n3g-n6b-ingame.png", (16, 766), (704, 766), (576, 624), 720),
         "beach-elf-house": ("n5a-elf-ingame.png", (0, 0), (688, 0), (672, 768), 1344)}


def pic(path):
    a = px.read_indexed(path)
    im = Image.new("RGBA", (a.shape[1], a.shape[0]))
    im.putdata([(0, 0, 0, 0) if v == 0 else (*PAL[v], 255) for v in a.flatten()])
    return im


def changed():
    names = subprocess.run(["git", "ls-tree", "-r", "--name-only", REV, *(f"art-source/interiors/{d}/" for d in ("dwarf", "tent", "shore"))],
                           cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    old = {n for n in names if n.endswith(".png")}
    for d in ("dwarf", "tent", "shore"):
        for f in sorted(os.listdir(os.path.join(HERE, d))):
            n = f"art-source/interiors/{d}/{f}"
            if not f.endswith(".png") or f.endswith("-shell.png") or f in ("set-sheet.png", "sample-room.png"):
                continue
            new = pic(os.path.join(ROOT, n))
            was = pic(io.BytesIO(subprocess.run(["git", "show", f"{REV}:{n}"], cwd=ROOT, capture_output=True, check=True).stdout)) if n in old else None
            if was is None or was.tobytes() != new.tobytes():
                yield f[:-4], was, new


def main():
    out = Image.new("RGBA", (1960, 6000), (52, 48, 46, 255))
    d, y = ImageDraw.Draw(out), 24
    ingame = Image.open(os.path.join(OUT, "n8-ingame.png")).convert("RGBA")
    for room, (f, day, night, (w, h), top) in ROOMS.items():
        first, x = Image.open(os.path.join(OUT, f)).convert("RGBA"), 16
        shots = [(n, s.crop((a, b, a + w, b + h))) for n, s, (a, b) in (
            ("day, before", first, day), ("day, after", ingame, (0, top)), ("night, before", first, night), ("night, after", ingame, (688, top)))]
        for n, s in shots:
            d.text((x, y - 14), f"{room}: {n}", fill=INK)
            s = s.resize((w * 5 // 9, h * 5 // 9), Image.LANCZOS)
            out.alpha_composite(s, (x, y))
            x += s.width + 10
        for i, (n, s) in enumerate(shots[:2]):
            out.alpha_composite(s.resize((w // 3, h // 3), Image.NEAREST), (x, y + i * (h // 3 + 8)))
        y += max(h * 5 // 9, 2 * (h // 3) + 8) + 30
    x, high = 16, 0
    for n, was, new in changed():
        both = [p.resize((p.width * 8, p.height * 8), Image.NEAREST) for p in (was, new) if p]
        w = sum(p.width + 6 for p in both)
        if x + w > out.width:
            x, y, high = 16, y + high + 30, 0
        d.text((x, y - 14), n + ("" if was else " (new)"), fill=INK)
        for p in both:
            g = Image.new("RGBA", p.size, GROUND)
            g.alpha_composite(p)
            out.alpha_composite(g, (x, y))
            x, high = x + p.width + 6, max(high, p.height)
        x += 14
    out.crop((0, 0, out.width, y + high + 16)).save(os.path.join(OUT, "n8-rooms.png"))
    print("wrote art-source/build/review/n8-rooms.png")


if __name__ == "__main__":
    main()

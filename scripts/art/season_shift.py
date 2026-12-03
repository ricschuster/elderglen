# Measures how a scene's colours shift between seasons in the owner's Stardew screenshots
# (the season screenshot method in docs/stardew-rules.md). Study only: it prints hue,
# saturation and value per colour group and writes side by side sheets; never copy the
# measured colours into a palette (ADR 0002, note 99).
# Run: python3 scripts/art/season_shift.py [base_season] [other seasons...]
#      default: Spring Summer Fall Winter
# Input: docs/reference/stardew/screenshots/seasons/<Season>_<spot>.png (git-ignored).
# Output: printed table, and art-source/build/review/season-<spot>.png (git-ignored).
import colorsys
import collections
import os
import sys
import warnings

from PIL import Image

warnings.filterwarnings("ignore", category=DeprecationWarning)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, "docs/reference/stardew/screenshots/seasons")
REVIEW = os.path.join(ROOT, "art-source/build/review")
SCALE = 3  # game zoom the shots were taken at (one game pixel is 3 by 3)
# Crop off the window title, the clock (right) and the toolbar (bottom) before measuring.
CROP = (60, 80, 260, 180)  # left, top, right margin, bottom margin
GROUPS = [("earth", 15, 55), ("green", 55, 175), ("blue", 175, 250)]


def group(h, s):
    if s < 0.2:
        return "grey"
    for name, lo, hi in GROUPS:
        if lo <= h < hi:
            return name
    return "other"


def load(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    left, top, rm, bm = CROP
    im = im.crop((left, top, w - rm, h - bm))
    return im.resize((im.width // SCALE, im.height // SCALE), Image.NEAREST)


def measure(path):
    sums = collections.defaultdict(lambda: [0, 0.0, 0.0, 0.0])
    hues = collections.Counter()
    for (r, g, b), n in collections.Counter(load(path).getdata()).items():
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        h *= 360
        k = group(h, s)
        acc = sums[k]
        acc[0] += n
        acc[1] += n * h
        acc[2] += n * s
        acc[3] += n * v
        if k == "green":
            hues[int(h // 15) * 15] += n
    total = sum(a[0] for a in sums.values())
    out = {k: (a[0] / total, a[1] / a[0], a[2] / a[0] * 100, a[3] / a[0] * 100) for k, a in sums.items()}
    return out, hues


def sheet(spot, seasons):
    ims = [Image.open(os.path.join(SHOTS, f"{s}_{spot}.png")).convert("RGB") for s in seasons]
    w, h = ims[0].width // 2, ims[0].height // 2
    out = Image.new("RGB", (w * len(ims) + 4 * (len(ims) - 1), h), (30, 30, 30))
    for i, im in enumerate(ims):
        out.paste(im.resize((w, h), Image.NEAREST), (i * (w + 4), 0))
    os.makedirs(REVIEW, exist_ok=True)
    out.save(os.path.join(REVIEW, f"season-{spot}.png"))


def main():
    seasons = sys.argv[1:] or ["Spring", "Summer", "Fall", "Winter"]
    spots = sorted({f.split("_", 1)[1][:-4] for f in os.listdir(SHOTS) if f.startswith(seasons[0] + "_")})
    for spot in spots:
        have = [s for s in seasons if os.path.exists(os.path.join(SHOTS, f"{s}_{spot}.png"))]
        print(f"\n{spot}")
        for s in have:
            out, hues = measure(os.path.join(SHOTS, f"{s}_{spot}.png"))
            cols = "  ".join(
                f"{k}:{p * 100:3.0f}% h{h:3.0f} s{sa:3.0f} v{v:3.0f}"
                for k, (p, h, sa, v) in sorted(out.items())
                if p > 0.03
            )
            gt = sum(hues.values()) or 1
            hist = " ".join(f"{b}:{hues[b] * 100 // gt}" for b in range(45, 200, 15) if hues[b] * 100 // gt)
            print(f"  {s:7} {cols}\n          green hue %: {hist}")
        sheet(spot, have)
    print(f"\nsheets: {REVIEW}/season-<spot>.png")


if __name__ == "__main__":
    main()

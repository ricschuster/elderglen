"""Ground shadows for art review images, the same as the game draws them (note 125 step 3).

Owner, 2026-12-09: review images show the game's shadows, so a sprite is judged as it stands
in the game. Mirrors `src/core/shadow.ts` (`ovalShadowMask`, `SHADOW_TINTS`, `STEP`) and the
sizes in `src/scenes/shadows.ts`: `propShadow` for standing pictures (machines; foot from
`standing` in `src/scenes/farm-draw.ts`) and `FollowShadow` for people (foot 10).
"""

import math

from PIL import Image

TINTS = {"grass": ((10, 56, 64), 0.52), "dirt": ((84, 32, 30), 0.6)}
CENTRE, RIM = 1.0, 0.4
SPIKE_DEPTH, SPIKES = 0.14, 16  # GROUND_SHADOW in src/core/shadow.ts


def _wobble(n):
    v = math.sin(n * 127.1 + 311.7) * 43758.5453
    return v - math.floor(v)


def oval_mask(w, h):
    rx, ry = w / 2, h / 2
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            dx, dy = (x + 0.5 - rx) / rx, (y + 0.5 - ry) / ry
            t = (math.atan2(dy, dx) / (2 * math.pi) + 0.5) * SPIKES
            tooth = abs(t - math.floor(t) - 0.5) * 2
            cut = SPIKE_DEPTH * (0.6 * tooth + 0.4 * _wobble(math.floor(t)))
            d = math.hypot(dx, dy) / (1 - cut)
            v = 0.0
            if d <= 0.66:
                v = CENTRE
            elif d <= 0.86:
                v = RIM
            elif d <= 1:
                v = RIM if (x + y) % 2 == 0 else 0.0
            row.append(v)
        rows.append(row)
    return rows


def prop_size(sprite_width):
    """propShadow's oval for a standing picture `sprite_width` wide (`standing`'s foot)."""
    foot = min(max(round(sprite_width * 0.7), 8), 24)
    w = max(foot + 2, 7)
    return w, min(max(round(w * 0.3), 3), 5)


def figure_size(foot=10):
    """FollowShadow's oval for a person, animal or pet."""
    w = max(round(foot), 6)
    return w, max(round(w * 0.4), 4)


def shadow(size, tint, k):
    """The oval at scale k as an RGBA image."""
    w, h = size
    rgb, alpha = TINTS[tint]
    im = Image.new("RGBA", (w, h))
    for y, row in enumerate(oval_mask(w, h)):
        for x, v in enumerate(row):
            if v > 0:
                im.putpixel((x, y), (*rgb, round(255 * v * alpha)))
    return im.resize((w * k, h * k), Image.NEAREST)


def under(canvas, cx, ground, size, tint, k):
    """Composite the shadow centred on x `cx` and on `ground`, the sprite's bottom edge (both
    canvas pixels), as the game centres it; call before the sprite goes on top."""
    sh = shadow(size, tint, k)
    canvas.alpha_composite(sh, (round(cx - sh.width / 2), round(ground - sh.height / 2)))

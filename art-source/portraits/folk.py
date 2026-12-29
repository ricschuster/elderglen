"""What the villagers' portraits share: skins, and the plain parts of a bust. Faces are drawn per person."""
from paintbox import moved, oval, shape, stroke, tone  # noqa: F401  (re-exported for the portraits)

# line, lit line, deep shade, shade, base, light, highlight, lip
SKINS = {
    "fair": ("skin1", "skin2", "skin3", "skin4", "skin5", "skin5", "skin5", "cloth5"),
    "warm": ("skin1", "skin2", "skin2", "skin3", "skin4", "skin4", "skin5", "cloth4"),
    "tan": ("skin1", "skin1", "skin1", "skin2", "skin3", "skin4", "skin5", "fruit3"),
    "deep": ("bark1", "soil1", "bark2", "bark3", "dirt1", "roof3", "roof4", "skin2"),
    "dark": ("bark0", "bark1", "bark1", "soil2", "bark3", "dirt1", "roof3", "skin2"),
    "stone": ("stone0", "stone1", "stone1", "stone2", "stone3", "stone3", "stone4", "timber3"),
}


def key(skin, lash, pupil, iris, light, brow, **more):
    """Letters for hand rows: d D s m b l h F from the skin; K lash, P I i the eye, W w its white, B the brow."""
    return dict(zip("dDsmblhF", SKINS[skin])) | {
        "K": lash, "P": pupil, "I": iris, "i": light, "W": "linen4", "w": "linen3", "B": brow} | more


def head(p, skin, points, plane=((14, 8, 1), (38, 8, 1), (40, 22), (37, 33), (32, 40), (28, 46), (23, 52, 1), (12, 50, 1))):
    """The face: a shade that follows its far edge and a light plane that rounds the near cheek."""
    line, lit, _, shade, base, light = SKINS[skin][:6]
    face = shape(*points)
    p.part(face, base, [(shape(*plane), light), (face & ~moved(face, -4, -3), shade)], line, lit)
    return face


def ear(p, skin, points, inner):
    line, lit, _, shade, base = SKINS[skin][:5]
    p.part(shape(*points), base, [(shape(*inner), shade)], line, lit)


def neck(p, skin, left=26, right=39):
    line, _, _, shade, base = SKINS[skin][:5]
    p.part(shape((left, 44, 1), (right, 44, 1), (right + 1, 61, 1), (left - 1, 61, 1)), base,
           [(shape((left - 1, 44, 1), (right + 1, 44, 1), (right + 1, 61, 1), (left + 8, 58), (left + 1, 53.5)), shade)], line)


def shirt(p, tones, left=10, right=56, dip=58.5, collar=(26, 39)):
    """Shoulders and a neckline. tones: line, shade, base, light."""
    line, shade, base, light = tones
    a, b = collar
    p.part(shape((left, 64, 1), (left + 2, 59), (left + 8, 55.5), (a, 53, 1), ((a + b) / 2, dip), (b, 53, 1),
                 (right - 8, 55.5), (right - 2, 59), (right, 64, 1)), base, [
        (shape((b + 2, 52, 1), (right + 2, 53, 1), (right + 2, 65, 1), (right - 8, 65, 1), (right - 10, 59)), shade),
        (stroke((left + 4, 60), (left + 8, 57), (a - 2, 55), width=1.8), light),
    ], line)


def collar(p, tones, a=(25, 51), b=(40, 51), tip=(32, 58)):
    """Two points, the far one a little shorter."""
    line, _, base, light = tones
    p.part(shape((a[0] - 3, a[1] + 3, 1), (*a, 1), (*tip, 1), (tip[0] - 5, tip[1] + 4, 1)), light, [], line)
    p.part(shape((b[0] + 3, b[1] + 2, 1), (*b, 1), (*tip, 1), (tip[0] + 5, tip[1] + 3, 1)), base, [], line)


def vest(p, tones, left=15, right=50, top=54):
    """Waistcoat fronts, open in the middle."""
    line, shade, base, light = tones
    p.part(shape((left, top + 2, 1), (left + 6, top, 1), (31, 65, 1), (left + 1, 65, 1)), base, [(stroke((left + 3, top + 2), (left + 4, 65), width=1.2), light)], line)
    p.part(shape((right, top + 2, 1), (right - 6, top, 1), (34, 65, 1), (right - 1, 65, 1)), shade, [], line)


def bib(p, tones, left=16, right=49, top=61.5):
    """Overall or apron straps and the top edge of the bib."""
    line, shade, base, light = tones
    p.part(shape((left, 56, 1), (left + 5, 54, 1), (left + 9, top, 1), (right - 8, top, 1), (right - 5, 54, 1), (right, 56, 1),
                 (right - 1, 65, 1), (left + 2, 65, 1)), base, [
        (shape((right - 11, 53, 1), (right + 2, 53, 1), (right + 2, 66, 1), (right - 11, 66, 1)), shade),
        (stroke((left + 3, 56), (left + 6, 63), width=1), light),
    ], line)


def curls(p, tones, rounds):
    """A cloud of curls: one mass with a bumpy edge, each curl lit at its top left."""
    line, shade, base, light = tones
    mass = oval(*rounds[0])
    for r in rounds[1:]:
        mass = mass | oval(*r)
    p.part(mass, base, [(mass & ~moved(mass, -4, -4), shade)], line)
    for n, (x, y, rx, ry) in enumerate(rounds):
        p.fill(stroke((x + rx * 0.6, y - ry * 0.3), (x + rx * 0.4, y + ry * 0.5), (x - rx * 0.3, y + ry * 0.6), width=1), shade, mass)
        if n % 2 == 0 and x < 38:
            p.fill(stroke((x - rx * 0.5, y), (x - rx * 0.1, y - ry * 0.5), width=1), light, mass)

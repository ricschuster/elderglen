"""Korvi, the mountain smith (docs/portrait-sheets/korvi.md)."""
from paintbox import Portrait, oval, shape, stroke, tone

p = Portrait()

# Shoulders like a door: dark brown shirt, forge apron on one broad strap.
p.part(shape((20, 46, 1), (45, 46, 1), (47, 58, 1), (18, 58, 1)), "skin3", [(shape((19, 46, 1), (47, 46, 1), (47, 58, 1), (32, 58), (21, 53)), "skin2")], "skin0")
p.part(shape((0, 64, 1), (1, 57), (7, 52), (19, 50, 1), (32, 56), (46, 50, 1), (58, 52), (63, 57), (64, 64, 1)), "timber1", [
    (shape((50, 50, 1), (65, 52, 1), (65, 65, 1), (57, 65, 1), (56, 57)), "timber0"),
    (stroke((4, 58), (9, 54), (18, 53), width=2), "siding3"),
], "timber0")
p.part(shape((14, 51, 1), (21, 50, 1), (27, 59, 1), (40, 60, 1), (52, 51, 1), (55, 53, 1), (52, 65, 1), (17, 65, 1)), "bark4", [
    (shape((38, 50, 1), (58, 50, 1), (58, 66, 1), (38, 66, 1)), "bark3"),
], "bark1")

# Ears, small and set close.
p.part(oval(13.5, 33.5, 3.5, 5), "skin3", [(oval(14, 34, 1.6, 3), "skin2")], "skin0", "skin1")
p.part(oval(51, 34, 3, 4.5), "skin2", [], "skin0")

# Head: square, the jaw as wide as the brow.
face = shape((32, 13), (43, 14), (49, 20), (50, 32), (49, 41), (44.5, 48), (37, 52.5), (28, 52.5), (20.5, 48.5), (15.8, 42), (14.5, 32), (15.5, 20), (21, 14))
p.part(face, "skin3", [
    (shape((18, 20), (25, 18.5), (29, 21), (24, 23), (18, 23)), "skin4"),
    (shape((43, 14, 1), (52, 20, 1), (52, 48, 1), (40, 54, 1), (26, 54, 1), (37, 49), (43, 42), (45, 31), (44, 22)), "skin2"),
], "skin0", "skin1")

# Hair, dragged back off a low forehead.
p.part(shape((14, 31, 1), (11.5, 21), (16, 11), (26, 6.5), (38, 6), (48, 10), (53, 19), (51.5, 31, 1), (49.5, 26, 1), (46.5, 23, 1), (46, 20), (41, 18.5, 1), (37, 16.5), (33, 18.5, 1), (30, 16.5), (24.5, 19.5, 1), (22.5, 18.5), (19, 21, 1), (18, 25, 1)), "hair3", [
    (shape((47, 8, 1), (55, 16, 1), (53, 33, 1), (49, 28, 1), (47, 18)), "hair2"),
    (stroke((35, 17), (39, 11), (46, 11), width=1), "hair2"),
    (stroke((28, 18), (28, 12), (32, 8), width=1), "hair2"),
    (stroke((19, 18), (20, 13), (24, 9), width=1), "hair2"),
    (stroke((16, 19), (19, 12.5), (22, 10), width=1.8), "hair4"),
], "hair0", "hair1")

# The hairline is roots and loose ends, not an edge.
hair = [px_tone for px_tone in (tone("hair0"), tone("hair1"))]
skin = [tone("skin%d" % n) for n in (2, 3, 4)]
for y in range(14, 30):
    for x in range(15, 50):
        if p.idx[y, x] in hair and (p.idx[y + 1, x] in skin or p.idx[y, x + 1] in skin or p.idx[y, x - 1] in skin):
            p.idx[y, x] = tone("hair2" if (x * 7 + y * 3) % 5 else "hair3")
p.dots("hair2", (17, 27), (17, 28), (18, 26), (48, 27), (48, 28), (47, 26))
p.fill(stroke((17, 26), (15.5, 30), (16.5, 34), width=1), "hair3")
p.idx[21, 11] = p.idx[0, 0]
p.dots("hair1", (12, 21))

# The braid, thick as a wrist, over the near shoulder.
for x, y, rx, ry in [(50, 44, 5, 4), (52, 49.5, 6, 4.5), (48.5, 55.5, 6.5, 4.5), (50, 62, 6, 4.5)]:
    p.part(oval(x, y, rx, ry), "hair3", [
        (shape((x + 1, y - ry, 1), (x + rx, y - ry, 1), (x + rx, y + ry, 1), (x - rx / 2, y + ry, 1), (x + rx / 3, y)), "hair2"),
        (stroke((x - rx / 1.7, y), (x - 1, y - ry / 2), width=1), "hair4"),
    ], "hair0")
FACE = {"K": "bark0", "b": "hair2", "B": "hair1", "P": "trim0", "I": "bark2", "i": "bark3", "W": "linen4", "w": "linen3",
        "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "5": "skin5", "F": "fruit3"}
# Brows: strong and level.
p.rows(18, 23, FACE, "..bbbbbbb.", "bbbbbbbbbb", "BB...BBBBB")
p.rows(36, 24, FACE, "bbbbbbbb..", "bbbbbbbbbb", "BBB.......")
# Eyes: long and level, the lid resting on the iris.
p.rows(18, 28, FACE, "..222222..", ".KKKKKKKK.", "KKWIPPIWWK", ".wWIPPIWw.", "..wwiiww..", "...2222...")
p.rows(36, 28, FACE, "..222222..", ".KKKKKKKK.", "KWIPPIWWKK", ".WIPPIWWw.", "..wiiwww..", "...2222...")
p.dots("linen4", (21, 30), (38, 30))
# Nose: broad, short, the wings as wide as the mouth is stern.
p.rows(27, 29, FACE, "....42....", "....42....", "....442...", "...4442...", "...44432..", "..344432..", ".34454322.", "2344443322", "2333333221", ".11222211.")
# Mouth: a straight line.
p.rows(26, 43, FACE, ".111111111.", "..FFFFFFF..", "...22222...")
# A stud in the ear.
p.dots("gold3", (12, 37))
p.dots("gold1", (12, 38))
p.dots("hair0", (50, 27), (50, 28), (50, 29), (50, 30))
p.save("korvi")

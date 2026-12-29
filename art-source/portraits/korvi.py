"""Korvi, the mountain smith (docs/portrait-sheets/korvi.md)."""
from paintbox import Portrait, oval, shape, stroke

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
    (shape((14, 14, 1), (36, 14, 1), (39, 24), (36, 34), (27, 42), (15, 40, 1)), "skin4"),
    (shape((45, 14, 1), (52, 20, 1), (52, 48, 1), (40, 54, 1), (28, 54, 1), (39, 49), (45.5, 42), (47, 30)), "skin2"),
], "skin0", "skin1")

# Hair, dragged back off a low forehead.
p.part(shape((14, 31, 1), (11.5, 21), (16, 11), (26, 6.5), (38, 6), (48, 10), (53, 19), (51.5, 31, 1), (49, 25), (45, 19.5), (38, 16.5), (31, 16), (24, 18), (18.5, 23)), "hair3", [
    (shape((47, 8, 1), (55, 16, 1), (53, 33, 1), (49, 28, 1), (47, 18)), "hair2"),
    (stroke((35, 17), (39, 11), (46, 11), width=1), "hair2"),
    (stroke((28, 18), (28, 12), (32, 8), width=1), "hair2"),
    (stroke((19, 18), (20, 13), (24, 9), width=1), "hair2"),
    (stroke((16, 19), (19, 12.5), (22, 10), width=1.8), "hair4"),
], "hair0", "hair1")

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
# Eyes: a level look, wide open under the ledge.
p.rows(18, 28, FACE, "..33333..", ".KKKKKKKK", "KWIPPIWWK", "KWIPPIWW.", ".WIPPIWw.", "..IiiIw..", "..3333...")
p.rows(37, 28, FACE, "..3333...", "KKKKKKKK.", "KWIPPIWWK", ".WIPPIWWK", ".WIPPIWw.", "..IiiIw..", "...222...")
p.dots("linen4", (21, 30), (40, 30))
# Nose: broad and round.
p.rows(27, 33, FACE, "...444...", "..4444...", "..44443..", ".3444432.", ".3444332.", "..22222..")
# Mouth: a straight line, and one corner not quite holding it.
p.rows(26, 43, FACE, "..........1.", "11111111111.", "..FFFFFFF...", "....333.....")
# A stud in the ear.
p.dots("gold3", (12, 37))
p.dots("gold1", (12, 38))
p.dots("hair0", (50, 27), (50, 28), (50, 29), (50, 30))
p.save("korvi")

"""Aurelle, the healer (docs/portrait-sheets/aurelle.md)."""
from paintbox import Portrait, shape, stroke

p = Portrait()

# Turned a very little. The long hair behind neck and shoulders.
p.part(shape((18, 20, 1), (15, 40), (13, 64, 1), (52, 64, 1), (50, 40), (46, 20, 1)), "thatch4", [], "thatch3")
# Neck and a plain white dress, buttoned high.
p.part(shape((26, 40, 1), (38, 40, 1), (38.5, 52), (41, 60, 1), (24, 60, 1), (26.5, 53)), "skin5", [
    (shape((25, 40, 1), (40, 39, 1), (41, 60, 1), (35, 60, 1), (34, 52), (26, 47.5, 1)), "skin4"),
], "skin2")
p.part(shape((9, 64, 1), (12, 60), (19, 57), (26, 54, 1), (32, 57), (38.5, 54, 1), (46, 57), (53, 60), (56, 64, 1)), "limewash6", [
    (shape((38, 53, 1), (57, 56, 1), (57, 65, 1), (43, 65, 1), (41, 59)), "glass3"),
], "limewash1", "limewash2")
p.fill(stroke((26, 57), (32, 60), (39, 57), width=1), "glass2")
p.fill(stroke((32, 60), (32, 64), width=1), "glass2")

# The far ear, half behind the hair.
p.part(shape((18, 33, 1), (12, 29), (8, 23), (5.5, 14, 1), (12, 19), (18, 25, 1)), "skin5",
       [(shape((16, 30), (12, 26), (9, 20), (13, 23), (17, 27)), "skin4")], "skin1", "skin2")
# Head: a soft oval, fuller in the cheek than most elves.
face = shape((31, 9), (39, 11), (44.5, 18), (45, 29), (42.5, 37), (36.5, 44), (30.5, 47), (25, 45), (19.5, 38.5), (17.8, 31), (18, 21), (23, 12))
p.part(face, "skin5", [
    (shape((38, 9, 1), (47, 14, 1), (47, 36, 1), (35, 49, 1), (29, 49, 1), (36, 42), (40, 35), (42, 28), (41.5, 19)), "skin4"),
], "skin1", "skin2")

# Hair: long and straight, parted over the far eye, tucked behind the near ear.
p.part(shape((28, 5, 1), (20, 7), (15.5, 15), (14, 28), (13, 45), (10, 64, 1), (18, 64, 1), (20.5, 50), (19, 38), (18.5, 28), (21, 17), (28, 10, 1)), "thatch6", [
    (stroke((27, 9), (20, 18), (17.5, 30), (18, 46), (16, 63), width=1.6), "thatch5"),
], "thatch3", "thatch4")
p.part(shape((27, 5, 1), (37, 4.5), (46, 9), (50.5, 19), (51, 32), (52, 48), (55, 64, 1), (45, 64, 1), (45.5, 50), (44.5, 40), (45, 30), (43, 20), (37, 13), (27, 10, 1)), "thatch6", [
    (shape((47, 9, 1), (54, 20, 1), (54, 45, 1), (57, 66, 1), (51, 66, 1), (49, 48), (48.5, 30), (48, 18)), "thatch5"),
    (stroke((30, 9), (39, 12.5), (45, 21), (47, 31), (47, 46), (48, 63), width=1.4), "thatch5"),
], "thatch3", "thatch4")
# One broken light across the crown.
p.fill(stroke((19, 14), (22, 10), width=1.6), "thatch7")
p.fill(stroke((36, 8), (41.5, 11), width=1.8), "thatch7")
# The near ear, clear of the hair.
p.part(shape((46, 35, 1), (53, 30), (58, 21), (61, 9, 1), (52.5, 17), (46, 26, 1)), "skin5", [
    (shape((48, 32), (53, 26), (58, 14), (52, 20), (48, 28)), "skin4"),
    (stroke((49, 30), (54, 22), (58, 15), width=1), "skin3"),
], "skin1", "skin2")

FACE = {"K": "bark1", "b": "thatch4", "P": "water1", "I": "water3", "i": "water5", "W": "linen4", "w": "linen3",
        "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "5": "skin5", "F": "cloth5", "f": "cloth4"}
# Brows: fine and level.
p.rows(20, 20, FACE, "..bbbb.", "bbb....")
p.rows(32, 20, FACE, ".bbbbb...", "bb...bbb.")
# Eyes: large, the lids lowered a little, as if reading.
p.rows(19, 23, FACE, "..3333..", ".444444.", ".KKKKKKK", "KWIPPIWK", ".WIPPIW.", ".wIiiIw.", "..333...")
p.rows(31, 23, FACE, "..33333..", ".4444444.", "KKKKKKKK.", ".WIPPIWWK", ".WIPPIWW.", ".wIiiIww.", "...3333..")
p.dots("linen4", (21, 26), (34, 26))
# Nose: small and straight, shaded down to the tip.
p.rows(27, 28, FACE, "...43", "...43", "...43", "...43", "..443", "..443", "3..33", ".233.")
# Mouth: closed, kind.
p.rows(25, 38, FACE, "2......2", ".222222.", "..FFFF..", "...44...")
# The hair edge runs clean behind the neck.
p.dots("thatch4", (45, 39), (45, 49))
p.dots("thatch5", (18, 49))
p.dots("thatch3", (19, 49))
p.dots("thatch4", (44, 39), (20, 49))
p.idx[63, [9, 55]] = p.idx[0, 0]
p.save("aurelle")

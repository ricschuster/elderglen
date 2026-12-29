"""Rosmarin, the hermit (docs/portrait-sheets/rosmarin.md)."""
from paintbox import Portrait, shape, stroke, tilt

p = Portrait()

# Neck and a dark green dress.
p.part(shape((8, 64, 1), (10, 58), (17, 53, 1), (47, 53, 1), (54, 58), (57, 64, 1)), "needle2", [
    (shape((44, 52, 1), (58, 54, 1), (58, 65, 1), (49, 65, 1), (47, 58)), "needle1"),
], "water0")
with tilt(5, 32, 52):  # the head tips, following a thought
    outer = shape((34, 3), (25, 3.5), (13, 0.5, 1), (15.5, 8), (10.5, 18), (9, 32), (11, 44), (16, 53), (24, 60, 1), (41, 60, 1), (49, 53), (54, 43), (55, 30), (53, 17), (46, 7.5))
    inside = shape((32, 10.5), (41, 12), (48, 20), (50, 31), (48, 42), (43, 50), (35, 57, 1), (30, 57, 1), (21, 50), (16, 42), (14.5, 31), (16, 20), (23, 12))
    p.fill(inside, "needle0")
    p.part(shape((26, 44, 1), (39, 44, 1), (40, 57.5, 1), (25, 57.5, 1)), "skin3", [(shape((25, 44, 1), (40, 44, 1), (40, 56, 1), (33, 56), (26, 52)), "skin2")], "skin1")
    # Head: broad at the cheekbone, small and pointed in the chin.
    face = shape((32, 13), (41, 15), (46, 22), (47.5, 31), (45.5, 39), (40, 46.5), (34, 51), (31, 51), (24.5, 47), (19, 39.5), (17, 31), (18, 22), (23, 15))
    p.part(face, "skin4", [
        (shape((41, 14, 1), (49, 20, 1), (49, 38, 1), (38, 53, 1), (31, 53, 1), (38, 46), (43, 38), (44, 30), (43, 22)), "skin3"),
    ], "skin1", "skin2")
    # Very dark hair, parted, a grey lock on one side.
    p.part(shape((30, 10, 1), (21, 13), (16, 23), (15, 35), (18, 45, 1), (19.5, 38), (19, 30), (22, 23), (28, 18), (31, 12, 1)), "wool0", [
        (stroke((27, 14), (20.5, 21), (17.5, 31), width=2.2), "wool3"),
        (stroke((26, 14), (21, 19.5), width=1.2), "wool4"),
    ], "bark0")
    p.part(shape((29, 10, 1), (41, 11), (48, 20), (49.5, 33), (47, 43, 1), (46.5, 35), (45, 26), (40, 20), (33, 17.5), (29, 14, 1)), "wool0", [
        (stroke((34, 13), (42, 16.5), (46.5, 25), width=1.6), "wool2"),
    ], "bark0")
    # The hood: a soft peak fallen to one side.
    p.part(outer & ~inside, "needle3", [
        (shape((48, 6, 1), (58, 18, 1), (57, 46, 1), (44, 62, 1), (36, 61, 1), (48, 50), (52, 40), (52, 26)), "needle2"),
        (shape((9, 36, 1), (14, 46), (24, 56), (32, 62, 1), (20, 62, 1), (8, 48, 1)), "needle2"),
        (stroke((15, 3), (21, 7), (30, 6.5), width=1), "needle2"),
        (stroke((13, 24), (18, 13), (27, 8.5), width=2.2), "needle4"),
    ], "water0", "needle0")

FACE = {"K": "bark0", "b": "wool1", "g": "wool2", "P": "moss0", "I": "moss1", "i": "moss3", "W": "linen4", "w": "linen3",
        "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "5": "skin5", "F": "fruit2", "f": "cloth4"}
# Brows: one drifting up.
p.rows(22, 23, FACE, "...bbbb.", ".bbbbbbb", "ggb.....")
p.rows(38, 26, FACE, ".bbbbbb.", "bbbbbbbg")
# Eyes: large, gone to something just past you.
p.rows(21, 28, FACE, "..33333..", ".KKKKKKK.", "KWWIPPIWK", "K.WIPPIW.", "..wIiiIw.", "...333...")
p.rows(37, 30, FACE, "..3333...", ".KKKKKKK.", "KWWIPPIKK", ".WWIPPIWK", ".wwIiiIw.", "...333...")
p.dots("linen4", (25, 30), (41, 32))
# Nose: the longest of anyone here, with a round tip.
p.rows(28, 31, FACE, "....3..", "....3..", "....3..", "....3..", "....3..", "...5.3.", "...5.3.", "..55.3.", "..555.3", "2.555.3", "23.5.32", ".22222.")
# Mouth: closed, pleased, not telling.
p.rows(26, 44, FACE, "..........1", "1.......11.", ".11111111..", "...FFFF....", "....33.....")
p.save("rosmarin")

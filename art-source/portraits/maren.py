"""Maren, the mines trainer (docs/portrait-sheets/maren.md)."""
from paintbox import Portrait, oval, shape, stroke

p = Portrait()

# Loose hair behind.
p.part(shape((22, 8, 1), (40, 6, 1), (51, 16), (54, 28), (53, 35), (57.5, 43), (57, 51, 1), (52, 48.5), (49, 54, 1), (44, 50), (20, 50, 1), (16, 45), (10, 48, 1), (11.5, 40), (10, 33), (13, 24), (15, 14)), "timber0", [], "bark0")
# Neck, dark red shirt open at the throat.
p.part(shape((26, 42, 1), (41, 38, 1), (42, 52), (46, 64, 1), (22, 64, 1), (26, 53)), "dirt1", [
    (shape((25, 44, 1), (42, 37, 1), (46, 60, 1), (37, 60, 1), (36, 53), (26, 50, 1)), "bark3"),
], "bark1")
p.part(shape((9, 64, 1), (11, 59), (18, 55.5), (25, 53, 1), (33, 61, 1), (43, 52, 1), (52, 55), (59, 59), (61, 64, 1)), "cloth2", [
    (shape((46, 52, 1), (62, 54, 1), (63, 65, 1), (52, 65, 1), (50, 59)), "cloth1"),
    (stroke((17, 58), (24, 55.5), width=1.8), "cloth3"),
], "cloth0")

# Head: a rounded square, chin up.
face = shape((32, 9), (41, 11), (46.5, 18), (47, 29), (45, 38), (39, 46), (33, 49.5), (28.5, 49), (22, 44), (18, 36), (17, 28), (18, 18), (23, 11))
p.part(face, "dirt1", [
    (shape((16, 9, 1), (35, 9, 1), (39, 19), (36, 30), (27, 38), (17, 36, 1)), "roof3"),
    (shape((41, 10, 1), (49, 16, 1), (49, 38, 1), (38, 51, 1), (30, 51, 1), (38, 44), (43, 36), (44.5, 27), (43.5, 18)), "bark3"),
], "bark1", "soil1")

# Hair flying loose from a side part.
p.part(shape((25, 4.5, 1), (17.5, 9), (15, 18), (12, 27), (14.5, 34), (12, 41, 1), (16.5, 38), (18, 32, 1), (17.5, 25), (20, 15), (26, 10, 1)), "timber1", [
    (stroke((23, 9), (18, 18), (16, 30), width=1.2), "timber0"),
], "bark0")
p.part(shape((23, 4.5, 1), (34, 1.5), (45, 5), (52, 14), (54, 25), (52.5, 33), (56, 41), (53, 46, 1), (48.5, 42), (46, 47, 1), (46, 38), (47.5, 30), (45.5, 20), (38, 13), (24, 11, 1)), "timber1", [
    (stroke((28, 9), (40, 11), (48, 21), (49, 34), (51, 42), width=1.6), "timber0"),
    (shape((50, 10, 1), (57, 24, 1), (58, 46, 1), (53, 44, 1), (51, 32), (52, 22)), "timber0"),
    (shape((31, 4, 1), (40, 4.5, 1), (46, 9, 1), (47, 12, 1), (39, 7.5, 1)), "timber2"),
], "bark0")

FACE = {"K": "bark0", "b": "timber0", "P": "trim0", "I": "bark2", "i": "bark4", "W": "linen4", "w": "linen3",
        "0": "bark0", "1": "bark1", "3": "bark3", "4": "skin2", "D": "dirt1", "F": "fruit2", "T": "siding7"}
# Brows: up, ready for you.
p.rows(20, 19, FACE, "..bbbbb.", "bbbbbbbb", "bb......")
p.rows(35, 19, FACE, ".bbbbb...", "bbbbbbbb.", "......bbb")
# Eyes: large and bright.
p.rows(19, 24, FACE, "...3333..", "..KKKKKK.", ".KWIPPIWK", "KKWIPPIW.", "..WIPPIW.", "..wIiiI..", "...3333..")
p.rows(35, 24, FACE, "..33333..", ".KKKKKKK.", "KWIPPIWWK", ".WIPPIWWK", ".WIPPIWw.", "..IiiIw..", "...3333..")
p.dots("linen4", (22, 26), (37, 26))
# Nose: short and round.
p.rows(28, 32, FACE, ".44.", ".44.", "34443", ".333.")
# The grin: one clean band of light.
p.rows(24, 38, FACE, "1...........1", ".11111111111.", "..TTTTTTTTT..", "...1111111...", "....FFFFF....")
p.save("maren")

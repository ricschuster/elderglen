"""Rushie, the delta fisher (docs/portrait-sheets/rushie.md)."""
from paintbox import Portrait, shape, stroke, tilt

p = Portrait()

# Short hair, thick at the nape, behind the neck.
p.part(shape((17, 30, 1), (15.5, 42), (17, 48), (19, 53, 1), (22, 51), (25, 53, 1), (40, 52, 1), (43, 49.5), (46.5, 51, 1), (49, 45), (49, 30, 1)), "timber0", [], "bark0")
# Neck, faded blue shirt, collar up on one side, ochre fishing overalls.
p.part(shape((24, 46, 1), (41, 46, 1), (43, 59, 1), (22, 59, 1)), "dirt1", [(shape((23, 46, 1), (43, 46, 1), (43, 59, 1), (34, 58), (25, 54)), "bark3")], "bark1")
p.part(shape((8, 64, 1), (10, 58), (17, 54.5), (24, 53, 1), (32, 59, 1), (42, 53, 1), (49, 55), (55, 59), (57, 64, 1)), "glass1", [
    (shape((43, 53, 1), (58, 54, 1), (58, 65, 1), (49, 65, 1), (47, 59)), "glass0"),
    (stroke((12, 60), (17, 56.8), (22, 56), width=1.8), "glass2"),
], "water0")
p.part(shape((14, 55, 1), (19, 54, 1), (24, 61, 1), (41, 61, 1), (45, 54, 1), (50, 55, 1), (49, 65, 1), (17, 65, 1)), "gold2", [
    (shape((38, 53, 1), (52, 53, 1), (52, 66, 1), (38, 66, 1)), "gold1"),
], "gold0")
p.part(shape((21, 54, 1), (24, 50, 1), (32, 58, 1), (27, 62, 1)), "glass2", [], "water0")
p.part(shape((42, 51, 1), (46, 51, 1), (41, 59, 1), (32, 58, 1)), "glass1", [], "water0")

with tilt(-5, 32, 52):
    # Ears: broad, out past the hair, one with an old nick.
    p.part(shape((17, 43, 1), (11, 42), (5, 38), (1, 31, 1), (6, 30), (8, 32, 1), (10, 30.5, 1), (17, 32, 1)), "dirt1",
           [(shape((16, 40), (10, 38.5), (6, 34.5), (11, 33.5), (16, 35)), "bark3")], "bark1")
    p.part(shape((47, 43, 1), (54, 41), (59, 36), (62, 29, 1), (54, 29), (47, 32, 1)), "dirt1",
           [(shape((48, 40), (54, 37.5), (59, 32), (53, 32.5), (48, 35)), "bark3")], "bark1")
    # Head: wide and low, all cheek.
    face = shape((32, 15), (42, 17), (48.5, 24), (49.5, 33), (48.3, 40), (45, 46), (38, 50.5), (33, 52.3), (28.5, 51), (20.5, 46.5), (15.6, 40), (14.8, 34), (16, 25), (22, 17))
    p.part(face, "dirt1", [
        (shape((13, 18, 1), (36, 18, 1), (39, 27), (36, 36), (27, 44), (15, 42, 1)), "roof3"),
        (shape((44, 20, 1), (52, 27, 1), (52, 44, 1), (40, 53, 1), (29, 53, 1), (39, 48), (46, 41), (47.5, 32)), "bark3"),
    ], "bark1")
    # Hair: short, wind-cut, going every way.
    p.part(shape((18.5, 43, 1), (14, 37), (12, 27), (13.5, 20), (17, 14.5), (22, 11.5), (27, 10.5), (31, 9), (38, 9.2), (44, 12), (49, 17), (51.5, 24), (51.5, 32), (49.5, 38), (46, 43, 1), (47, 36), (47.3, 29), (44, 24), (37, 21.5), (31, 25, 1), (28, 22.5), (21, 25), (17.8, 31), (17.5, 37)), "timber1", [
        (shape((45, 12, 1), (54, 18, 1), (54, 36, 1), (49, 34, 1), (47, 24)), "timber0"),
        (stroke((24, 25), (26, 18), (31, 14), width=1), "timber0"),
        (stroke((37, 23), (38, 18), (43, 15), width=1), "timber0"),
        (shape((17, 21, 1), (20, 16, 1), (25, 13, 1), (23, 17, 1), (19, 23, 1)), "siding3"),
    ], "bark0")
FACE = {"K": "bark0", "b": "timber1", "P": "water0", "I": "water3", "i": "water5", "W": "linen4", "w": "linen3",
        "1": "bark1", "3": "bark3", "4": "skin2", "F": "skin2", "T": "siding7", "L": "roof4", "R": "roof3", "D": "dirt1"}
# Brows: one easy, one up.
p.rows(20, 28, FACE, "..bbbbb.", "bb.....b")
p.rows(36, 26, FACE, ".bbbbb..", "b.....bb")
# Eyes: one lid half down against the glare.
p.rows(19, 32, FACE, "..33333..", ".DDDDDDD.", "KKKKKKKKK", ".KWIPPIWK", "..wwiiw..", "..33333..")
p.rows(36, 31, FACE, "..33333...", ".KKKKKKKK.", "KWIPPIWWKK", ".WIPPIWW..", "..wiiww...", "...3333...")
p.dots("bark0", (18, 33), (46, 32))
p.dots("linen4", (22, 35), (39, 33))
# Nose: a round button with wide wings.
p.rows(28, 33, FACE, "...R3...", "...R3...", "...R3...", "..RR33..", ".RRLL33.", "RRRLRD33", "31D33113", "..3333..")
# One line beside the smile.
p.dots("bark3", (24, 42), (23, 43), (23, 44))
# The grin, all to one side.
p.rows(26, 42, FACE, "............1.", "...........11.", "1........1111.", ".11111111TT1..", "..TTTTTTT11...", "...111111.....", "...FFFFFF.....", "....FFFF......")
# A gold hoop, solid enough to read.
p.dots("gold3", (7, 41), (8, 41))
p.dots("gold2", (7, 42), (8, 42))
p.dots("gold0", (7, 43), (8, 43))
p.save("rushie")

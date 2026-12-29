"""Thalwen, the sea elf (docs/portrait-sheets/thalwen.md)."""
from paintbox import Portrait, shape, stroke

p = Portrait()

# Turned a little to her right. Back of the hair, and the inside of the coat's standing collar.
p.part(shape((18, 24, 1), (17, 36), (18, 43, 1), (47, 44, 1), (50, 36), (47, 24, 1)), "silver2", [], "silver1")
p.part(shape((15, 43, 1), (22, 42, 1), (42, 43), (52, 41, 1), (48, 60, 1), (17, 60, 1)), "siding2", [], "siding1")
# Long neck, teal shirt.
p.part(shape((26, 40, 1), (38, 38, 1), (38.5, 52), (42, 60, 1), (23, 60, 1), (26.5, 53)), "glass3", [
    (shape((25, 40, 1), (40, 38, 1), (42, 60, 1), (35, 60, 1), (34, 52), (26, 48, 1)), "glass2"),
], "glass0")
p.part(shape((21, 56, 1), (26, 54.5), (31, 57), (38, 54), (43, 54, 1), (43, 65, 1), (20, 65, 1)), "water3",
       [(shape((34, 53, 1), (44, 53, 1), (44, 65, 1), (35, 65, 1)), "water2"), (stroke((23, 58), (29, 58), width=1), "water5")], "water1")
# The coat: slim sloping shoulders, then a tall standing collar, the near side higher and wider.
p.part(shape((9, 64, 1), (11, 60), (17, 56, 1), (28, 64, 1)), "siding4", [(stroke((12, 61.5), (15, 59), (18, 58), width=1.6), "siding5")], "siding2")
p.part(shape((36, 64, 1), (49, 54, 1), (57, 58), (60, 64, 1)), "siding3", [], "siding1")
p.part(shape((13, 43, 1), (19, 48, 1), (23, 56), (30, 64, 1), (20, 64, 1), (15, 58), (13.5, 51)), "siding4", [
    (stroke((14.5, 46), (16.5, 54), (23, 63), width=1.6), "siding5"),
    (stroke((19, 50), (22, 57), (28, 64), width=1), "siding6"),
], "siding2")
p.part(shape((55, 39, 1), (46, 46, 1), (41, 55), (31, 64, 1), (46, 64, 1), (52, 58), (55, 50)), "siding3", [
    (stroke((47, 47), (42, 56), (34, 64), width=1), "siding5"),
    (shape((55, 40, 1), (57, 56, 1), (47, 66, 1), (43, 66, 1), (50, 57)), "siding2"),
], "siding1")
# A bit of sea glass holds the collar.
p.rows(24, 59, {"o": "siding1", "g": "water6", "G": "water7", "d": "water4"}, ".oo.", "oGgo", "ogdo", ".oo.")

# The far ear, half behind the hair.
p.part(shape((19, 33, 1), (13, 28), (9, 21), (7.5, 12, 1), (13, 18), (19, 25, 1)), "glass3",
       [(shape((17, 30), (13, 25), (10, 18), (14, 21), (18, 27)), "glass2")], "glass0", "glass1")

# Head: a long oval, narrow at the chin; the far cheek shows its bone.
face = shape((31, 8), (39, 11), (44, 19), (44, 29), (41, 37), (34, 44.5), (29, 47), (25, 45), (20.5, 38), (18.5, 32), (19, 26), (19.5, 18), (24, 11))
p.part(face, "glass3", [
    (shape((29, 8, 1), (23, 17), (20.5, 26, 1), (18, 26, 1), (18, 12, 1)), "glass2"),
    (shape((38, 9, 1), (46, 14, 1), (46, 34, 1), (33, 48, 1), (28, 48, 1), (34, 41), (37, 36), (41, 31), (41, 22)), "glass2"),
], "glass0", "glass1")

# Hair: a bob to the chin, parted over the far eye, falling in tapered locks.
p.part(shape((28, 5, 1), (21, 6.5), (16, 13), (14.5, 24), (14.5, 34), (16, 41), (21, 46, 1), (21.5, 41), (19.5, 35), (19, 27), (22, 17), (28, 9, 1)), "silver5", [
    (stroke((27, 8), (21, 17), (18, 28), (19, 40), width=1.6), "silver4"),
    (stroke((17, 32), (17.5, 38), (20, 44), width=1), "glass2"),
], "silver1", "silver2")
p.part(shape((27, 5, 1), (38, 5), (47, 11), (51.5, 22), (52, 34), (50, 42), (45, 47, 1), (45.5, 43), (42, 45, 1), (43, 38), (44, 30), (42.5, 21), (37, 13), (27, 9, 1)), "silver5", [
    (shape((46, 8, 1), (54, 20, 1), (54, 48, 1), (46, 48, 1), (49, 38), (48, 22)), "silver4"),
    (stroke((30, 8), (39, 13), (45, 24), (46, 34), (43.5, 44), width=1.6), "silver4"),
    (stroke((35, 7), (43, 13), (48, 24), (48, 36), (46, 45), width=1), "glass1"),
], "silver1", "silver2")
# One broken light across the crown.
p.fill(stroke((19, 14), (22, 9.5), width=1.4), "linen4")
p.fill(stroke((36, 9), (41, 12), width=1.4), "linen4")

# The near ear: a long blade through the hair, up and out.
p.part(shape((46, 35, 1), (53, 30), (58, 21), (61, 9, 1), (52.5, 17), (46, 26, 1)), "glass3", [
    (shape((48, 32), (53, 26), (58, 14), (52, 20), (48, 28)), "glass2"),
    (stroke((49, 30), (54, 22), (58, 15), width=1), "glass1"),
], "glass0")

# Behind the ear the hair runs on without a second line.
for y in range(24, 35):
    p.dots("silver5", (44, y))
    if y > 24:
        p.dots("glass1", (43, y))

FACE = {"K": "azure0", "D": "azure1", "A": "azure2", "a": "azure3", "W": "linen4", "w": "linen3", "0": "glass0", "1": "glass1", "2": "glass2",
        "3": "glass3", "h": "linen3", "l": "linen1", "L": "linen2", "k": "linen0"}
# Brows: high, thin arches.
p.rows(20, 20, FACE, "..111..", ".1...1.")
p.rows(32, 20, FACE, "..11111..", ".1.....1.")
# Eyes: wide open, looking past you; the far one narrower.
p.rows(19, 24, FACE, "..KKKK..", ".KwwwwK.", "KWDDDWWK", ".WDKDAW.", ".WDKDAW.", ".wAAaAW.", "..www2..", "...22...")
p.rows(32, 24, FACE, "..KKKKK..", ".KwwwwwKK", ".WDDDWWWK", ".WDKDAWW.", ".WDKDAWW.", ".wAAaAww.", "..wwww2..", "...222...")
p.dots("linen4", (21, 26), (34, 26))
# Nose: long and fine, its form in the shade beside it.
p.rows(26, 24, FACE, "....2", "....2", "...22", "...2.", "...2.", "...2.", "...2.", "...22", "...22", "h..12", "h..1.", ".12..")
# Mouth: just open.
p.rows(25, 38, FACE, "..l.ll..", ".llllll.", "..kkkk..", "..LLL...", "...22...")
p.save("thalwen")

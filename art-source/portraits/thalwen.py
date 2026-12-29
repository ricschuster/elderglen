"""Thalwen, the sea elf (docs/portrait-sheets/thalwen.md)."""
from paintbox import Portrait, shape, stroke

p = Portrait()

# Back of the hair, and the inside of the coat's standing collar behind the neck.
p.part(shape((18, 24, 1), (17, 36), (19, 44, 1), (46, 44, 1), (49, 36), (47, 24, 1)), "glass1", [], "silver1")
p.part(shape((14, 42, 1), (24, 44), (42, 44), (51, 42, 1), (47, 60, 1), (18, 60, 1)), "siding2", [], "siding1")
# Long neck, teal shirt.
p.part(shape((27, 40, 1), (38, 40, 1), (38, 54), (41, 60, 1), (24, 60, 1), (27, 54)), "glass3", [
    (shape((26, 40, 1), (40, 40, 1), (40, 60, 1), (35, 60, 1), (35, 52), (27, 49, 1)), "glass2"),
], "glass0")
p.part(shape((23, 55, 1), (28, 54), (33, 56), (38, 54), (43, 55, 1), (43, 65, 1), (22, 65, 1)), "water3",
       [(shape((35, 53, 1), (44, 53, 1), (44, 65, 1), (36, 65, 1)), "water2"), (stroke((25, 57), (31, 57.5), width=1), "water5")], "water1")
# The coat: slim sloping shoulders, then a tall standing collar with its corners turned out.
p.part(shape((8, 64, 1), (10, 59), (17, 55, 1), (30, 64, 1)), "siding4", [(stroke((11, 61), (14, 58), (18, 57), width=1.6), "siding5")], "siding2")
p.part(shape((36, 64, 1), (48, 55, 1), (55, 59), (57, 64, 1)), "siding3", [], "siding1")
p.part(shape((12, 40, 1), (20, 46, 1), (25, 56), (32, 64, 1), (21, 64, 1), (16, 58), (14, 51)), "siding4", [
    (stroke((14.5, 44), (17, 53), (24, 63), width=1.6), "siding5"),
    (stroke((20, 49), (24, 57), (30, 64), width=1), "siding6"),
], "siding2")
p.part(shape((53, 40, 1), (46, 46, 1), (41, 56), (34, 64, 1), (45, 64, 1), (50, 58), (52, 51)), "siding3", [
    (stroke((46, 49), (42, 57), (36, 64), width=1), "siding5"),
    (shape((52, 44, 1), (53, 58, 1), (46, 65, 1), (43, 65, 1), (48, 57)), "siding2"),
], "siding1")

# Head: a long oval, narrow at the chin, turned a little to her right.
face = shape((31, 8), (39, 11), (44, 19), (44, 29), (41, 37), (35, 45), (31, 47), (27, 45), (22, 39), (19, 30), (20, 18), (25, 11))
p.part(face, "glass3", [
    (shape((30, 8, 1), (23, 17), (20, 28), (22, 38, 1), (18, 36, 1), (18, 14, 1)), "glass2"),
    (stroke((28, 15), (30, 14), width=2), "linen4"),
    (shape((39, 10, 1), (46, 14, 1), (46, 34, 1), (36, 48, 1), (30, 48, 1), (37, 40), (41, 33), (41, 24)), "glass2"),
], "glass0", "glass1")

# Hair: a bob to the chin, parted left of the middle, its ends turned in.
left = shape((30, 5, 1), (22, 6), (16, 13), (14, 24), (14, 35), (17, 44), (23, 45, 1), (24, 42), (21, 36), (20, 27), (23, 17), (30, 9, 1))
right = shape((29, 5, 1), (39, 5.5), (48, 12), (51, 24), (51, 35), (48, 44), (42, 45, 1), (41, 42), (44, 36), (44, 26), (39, 16), (29, 9, 1))
p.part(left, "silver5", [
    (stroke((29, 6), (21, 11), (17, 22), (17, 34), width=3), "linen4"),
    (stroke((29, 8), (22, 17), (19, 28), (22, 41), width=1), "silver4"),
    (stroke((16, 34), (18, 41), (22, 44), width=1.4), "silver4"),
], "silver2")
p.part(right, "silver5", [
    (stroke((34, 6), (41, 9), (45, 16), width=2.4), "linen4"),
    (shape((47, 9, 1), (53, 20, 1), (53, 46, 1), (43, 46, 1), (48, 36), (48, 22)), "silver4"),
    (stroke((31, 8), (41, 15), (46, 28), (45, 38), (42, 44), width=1), "silver4"),
    (stroke((49, 26), (49, 36), (45, 43), width=1), "glass2"),
], "silver1")

# Ears: long blades through the hair, up and out; the far one shorter.
for ear, inner, base in [
    (shape((19, 34, 1), (13, 30), (7, 22), (4, 12, 1), (11, 18), (19, 26, 1)), shape((17, 31), (12, 27), (7, 17), (12, 21), (17, 28)), "glass3"),
    (shape((46, 34, 1), (52, 29), (57, 21), (59, 12, 1), (52, 18), (46, 26, 1)), shape((48, 31), (53, 25), (56, 18), (51, 21), (48, 27)), "glass3"),
]:
    p.part(ear, base, [(inner, "glass2")], "glass0", "glass1")

# A bit of sea glass holds the collar.
p.rows(25, 59, {"o": "siding1", "g": "water6", "G": "water7", "d": "water4"}, ".oo.", "oGgo", "ogdo", ".oo.")

FACE = {"K": "azure0", "D": "azure1", "A": "azure2", "a": "azure3", "W": "linen4", "w": "linen3", "1": "glass0", "2": "glass1", "3": "glass2",
        "4": "glass3", "5": "linen4", "c": "linen3", "l": "linen1", "L": "linen2", "k": "linen0", "s": "glass0", "S": "glass1"}
# Brows: high, thin arches.
p.rows(20, 20, FACE, "...SSS..", ".sS...S.", "s.......")
p.rows(33, 20, FACE, "..SSSS..", ".S....Ss", "........")
# Eyes: wide open, looking past you.
p.rows(20, 24, FACE, "...KKKK..", ".KKwwwwK.", "KKWDDDWWK", ".WWDKDAWW", ".WWDKDAWW", ".3WAAaAW.", "..3wwww..", "...333...")
p.rows(33, 24, FACE, "..KKKKK..", ".KwwwwwKK", ".WWDDDWWK", ".WWDKDAW.", ".WWDKDAW.", ".wWAAaAw.", "..3www3..", "...333...")
p.dots("linen4", (23, 26), (36, 26))
# A breath of colour high on the cheeks.
p.rows(21, 33, FACE, ".cc.", "cccc")
p.rows(37, 33, FACE, "cccc", ".cc.")
# Nose: long and fine. Mouth: just open.
p.rows(28, 27, FACE, "...3", "...3", "..53", "..53", "..53", "..553", ".5532", "33.22")
p.rows(27, 38, FACE, "..l.ll..", ".lllllll", "..kkkk..", "..LLLL..", "...33...")
p.save("thalwen")

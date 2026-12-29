"""Dunmar, the librarian (docs/portrait-sheets/dunmar.md)."""
from paintbox import Portrait, moved, oval, shape, stroke

p = Portrait()

# Shoulders nearly from side to side: shirt, then the waistcoat over it.
p.part(shape((1, 64, 1), (2, 54), (8, 48), (20, 45, 1), (45, 45, 1), (57, 48), (62, 54), (63, 64, 1)), "azure1", [
    (shape((52, 46, 1), (64, 50, 1), (64, 65, 1), (57, 65, 1), (57, 56)), "azure0"),
    (stroke((4, 56), (9, 50.5), (18, 47.5), width=2), "azure2"),
], "water0")
for side, base in [(shape((12, 47, 1), (20, 45, 1), (31, 64, 1), (11, 64, 1), (14, 55)), "paint3"),
                   (shape((45, 45, 1), (53, 47, 1), (51, 55), (54, 64, 1), (33, 64, 1)), "paint2")]:
    p.part(side, base, [(stroke((14, 49), (17, 57), (16, 64), width=1.4), "paint4")], "paint0")

# Ears: small and round for so wide a head.
for ear, inner in [(oval(13, 32, 4, 5.5), oval(13.5, 32.5, 2, 3.5)), (oval(51, 32, 4, 5.5), oval(50.5, 32.5, 2, 3.5))]:
    p.part(ear, "skin4", [(inner, "skin3")], "skin1", "skin2")

# Head: broad, flat at the crown.
face = shape((32, 9), (43, 10), (49, 16), (50, 28), (50, 38), (46, 47), (36, 53), (28, 53), (18, 47), (14, 38), (14, 28), (15, 16), (21, 10))
p.part(face, "skin4", [
    (shape((20, 14, 1), (30, 13, 1), (32, 20), (24, 23), (18, 22)), "skin5"),
    (shape((43, 9, 1), (52, 14, 1), (52, 48, 1), (42, 48, 1), (46, 38), (45, 26)), "skin3"),
], "skin1", "skin2")

# Hair, grey, parted on his right.
hair = shape((13, 30, 1), (11, 20), (14, 10), (23, 5), (34, 3), (45, 6), (52, 13), (53, 22), (51, 31, 1),
             (48, 26, 1), (47, 19), (42, 15), (33, 14), (23, 10, 1), (19, 15), (17, 20), (16, 27, 1))
p.part(hair, "stone3", [
    (shape((44, 4, 1), (55, 12, 1), (53, 32, 1), (47, 28, 1), (47, 17)), "stone2"),
    (stroke((24, 10), (33, 11), (43, 13), (48, 19), width=1.4), "stone2"),
    (stroke((25, 7), (34, 5.5), (43, 8), width=2), "stone4"),
    (stroke((25, 9), (35, 8.5), (44, 11), width=1), "stone2"),
    (stroke((14, 20), (16, 13), (20, 9), width=2), "stone4"),
], "stone1")
p.fill(stroke((23, 10), (24, 6), width=1), "stone1")

# Beard: short and broad, full at the cheek, combed to blunt points.
beard = shape((13, 30, 1), (17, 31, 1), (19, 38), (25, 40), (32, 39), (39, 40), (45, 38), (47, 31, 1), (51, 30, 1),
              (53.5, 38), (53, 45), (49, 51), (44, 55.5, 1), (42, 54, 1), (37, 59, 1), (34, 57, 1), (29, 59.5, 1), (26, 55.5, 1), (21, 57, 1), (15, 50), (11, 44), (11, 37))
p.part(beard, "stone3", [
    (shape((46, 34, 1), (55, 30, 1), (55, 48, 1), (44, 60, 1), (35, 60, 1), (41, 52), (46, 44)), "stone2"),
    (stroke((14, 37), (15, 45), (20, 53), width=2), "stone4"),
    (stroke((20, 42), (22, 49), (26, 55), width=1), "stone2"),
    (stroke((28, 49), (28, 53), (29, 57), width=1.4), "stone4"),
    (stroke((35, 49), (35, 53), (34, 57), width=1), "stone2"),
    (stroke((44, 47), (43, 51), (41, 55), width=1), "stone1"),
    (stroke((49, 36), (50, 43), (47, 50), width=1), "stone3"),
], "stone1")
p.dots("stone1", (47, 32), (16, 32))
# Moustache: two sweeps, the near one laid over the other.
p.part(shape((31, 40, 1), (38, 39), (44, 42), (47, 48, 1), (39, 47), (32, 45, 1)), "stone3", [], "stone2")
p.part(shape((34, 39, 1), (26, 39), (20, 42), (15, 50, 1), (25, 47.5), (31, 45, 1), (35, 42, 1)), "stone4", [], "stone2")
p.dots("stone3", (14, 48), (15, 48), (16, 48), (17, 48), (18, 47), (19, 47), (17, 46), (16, 47), (17, 47))

FACE = {"K": "bark0", "k": "stone1", "g": "stone2", "G": "stone3", "H": "stone4", "B": "trim3", "O": "bark3", "W": "linen4", "w": "linen3",
        "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "5": "skin5"}
# The brow ridge and its shade; the left brow raised, its inner end level.
p.rows(17, 25, FACE, "..3333333333", ".33333333332", "..333333333.")
p.rows(35, 26, FACE, "2333333333..", ".222222222..")
p.rows(17, 20, FACE, "...HHHHHH....", ".HHHGGGGGGGG.", "HHGGGGGGGGGGg", "GGggkkkkkkkkk", "kk...........")
p.rows(35, 23, FACE, "..HHHHHHH...", "HHGGGGGGGGG.", "GGGGGGGGGGGg", "kkkkkkkkkggg", ".........kk.")
# Eyes: small and round, deep under the ridge.
p.rows(18, 28, FACE, "..KKKKKK.", ".KwBKKBWK", "..WBKKBW3", "...wBOw3.", "...333...", ".333.....")
p.rows(36, 28, FACE, ".KKKKKK..", "KWBKKBwK.", "3WBKKBW..", ".3wBOw...", "...333...", ".....333.")
p.dots("linen4", (21, 29), (39, 29))
# One line of thought over the raised brow.
p.rows(20, 17, FACE, "..44444...", "33.....33.")
# Nose: broad, with heavy wings.
p.rows(25, 28, FACE, "....4443....", "....5443....", "....5543....", "...35543....", "...455433...", "..34554432..", ".3445544332.", "2344555443321",
       "2344555443321", "12344444333.1".replace(".", "2"), ".112333221 1.".replace(" ", "1"), "...11..11...")
# Mouth: level, a slip of lip in the beard.
p.rows(27, 45, FACE, ".11111111.", "..222222..")
p.dots("stone4", (33, 6))
# A dwarf sits lower in the frame than tall people do.
p.idx = moved(p.idx, 0, 2)
p.save("dunmar")

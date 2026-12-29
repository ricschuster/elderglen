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

# Beard: short, broad and squared off, combed.
beard = shape((13, 30, 1), (17, 31, 1), (19, 38), (25, 40), (32, 39), (39, 40), (45, 38), (47, 31, 1), (51, 30, 1),
              (52, 42), (49, 53), (43, 55, 1), (32, 57), (21, 55, 1), (15, 52), (12, 42))
p.part(beard, "stone3", [
    (shape((45, 34, 1), (54, 30, 1), (52, 50, 1), (42, 60, 1), (30, 60, 1), (40, 53), (45, 44)), "stone2"),
    (stroke((15, 38), (17, 46), (21, 53), width=2), "stone4"),
    (stroke((21, 43), (23, 50), (26, 56), width=1), "stone2"),
    (stroke((27, 49), (28, 53), (29, 57), width=1.4), "stone4"),
    (stroke((36, 49), (35, 53), (34, 57), width=1), "stone2"),
    (stroke((43, 46), (41, 51), (39, 56), width=1), "stone2"),
], "stone1")
p.dots("stone1", (47, 32), (16, 32))
# Moustache.
p.part(shape((32, 39, 1), (38, 39), (43, 42), (47, 49, 1), (39, 47), (32, 44, 1), (25, 47), (16, 49, 1), (20, 42), (26, 39)), "stone4", [
    (shape((33, 38, 1), (48, 40, 1), (47, 48, 1), (39, 47), (33, 44, 1)), "stone3"),
], "stone2")

FACE = {"K": "bark0", "k": "stone1", "g": "stone2", "G": "stone3", "H": "stone4", "B": "trim3", "O": "bark3", "W": "linen4", "w": "linen3",
        "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "5": "skin5"}
# The brow ridge and its shade; the left brow raised a fraction.
p.rows(17, 26, FACE, "..3333333333", ".32222222222", "322222222223")
p.rows(35, 27, FACE, "333333333...", "2222222222..", "3222222222..")
p.rows(17, 22, FACE, "...HHHHHH..", ".HHHGGGGGG.", "HGGGGGGGGGg", "Ggg....gggg")
p.rows(35, 24, FACE, "...HHHHHG..", ".HHGGGGGGGg", "GGGGGGGGGgg", "gggg.....gg")
p.rows(18, 28, FACE, ".KKKKKKK.", "KwWBKKBWK", ".3WBKKOW3", "..wOBOw3.", "...3333..")
p.rows(36, 28, FACE, ".KKKKKKK.", "KWBKKBWwK", "3WBKKOW3.", ".wwOBOw..".replace("ww", "3w"), "..3333...")
p.dots("linen4", (21, 29), (38, 29))
# One line of thought over the raised brow.
p.rows(20, 19, FACE, "..44444...", "33.....33.")
# Nose: broad, with heavy wings.
p.rows(25, 28, FACE, "....4442....", "....5443....", "....5543....", "...35543....", "...455433...", "..34554432..", ".3445544332.", "2344555443321",
       "2344555443321", "12344444333.1".replace(".", "2"), ".112333221 1.".replace(" ", "1"), "...11..11...")
# Mouth: level, a slip of lip in the beard.
p.rows(27, 45, FACE, ".11111111.", "..222222..")
p.dots("stone2", (42, 49))
p.dots("stone4", (33, 6))
# A dwarf sits lower in the frame than tall people do.
p.idx = moved(p.idx, 0, 2)
p.save("dunmar")

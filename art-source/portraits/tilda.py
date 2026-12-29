"""Tilda, the carpenter (docs/portrait-sheets/tilda.md)."""
from paintbox import Portrait, shape, stroke

p = Portrait()

# The tail of hair, tied low and lying on one shoulder.
p.part(shape((38, 42, 1), (48, 43), (53, 50), (54.5, 58), (52, 64, 1), (46, 61, 1), (43, 64, 1), (39, 54, 1)), "timber1", [
    (shape((50, 44, 1), (57, 50, 1), (56, 65, 1), (50, 65, 1), (51, 54)), "timber0"),
    (stroke((45, 47), (47.5, 53), (47, 60), width=1), "timber2"),
    (stroke((44, 50), (45, 57), width=1), "timber0"),
], "bark0")
p.rows(43, 44, {"r": "cloth2", "d": "cloth0"}, "..drd", ".drrd", "drrd.")
# Neck, sandy shirt buttoned to one side, work overalls.
p.part(shape((25, 45, 1), (40, 45, 1), (41, 58, 1), (24, 58, 1)), "skin3", [(shape((24, 45, 1), (42, 45, 1), (42, 58, 1), (33, 57), (26, 53)), "skin2")], "skin1")
p.part(shape((9, 64, 1), (11, 58.5), (18, 55), (25, 53, 1), (31, 57), (40, 53, 1), (43, 56, 1), (45, 64, 1)), "siding5", [
    (shape((35, 56, 1), (42, 52, 1), (47, 65, 1), (35, 65, 1)), "siding4"),
    (stroke((12, 60.5), (18, 57), (24, 55.5), width=1.8), "siding6"),
], "siding2")
p.part(shape((15, 56, 1), (20, 54.5, 1), (24, 62, 1), (40, 62, 1), (42, 55, 1), (46, 57, 1), (46, 65, 1), (17, 65, 1)), "glass0", [(shape((36, 54, 1), (48, 54, 1), (48, 66, 1), (36, 66, 1)), "water2")], "water0")

p.part(shape((22, 55, 1), (24.5, 50.5, 1), (32, 58, 1), (28, 63, 1)), "siding6", [], "siding2")
p.part(shape((43, 54, 1), (40.5, 50.5, 1), (32, 58, 1), (38, 61.5, 1)), "siding5", [], "siding2")

# Two pencils, one behind each ear, no two alike: wood cone, dark point.
for ends, cone, wood, light in (
    (((9, 20), (19, 36)), ((5.5, 13.5, 1), (12, 19, 1), (7.5, 21.5, 1)), "gold2", "gold3"),
    (((53, 15), (48.5, 38)), ((55, 7, 1), (55.8, 15.5, 1), (50.6, 14.5, 1)), "cloth3", "cloth4"),
):
    p.fill(stroke(*ends, width=4.6), "hair0")
    p.fill(stroke(*ends, width=2.8), wood)
    (x, y), (u, v) = ends
    p.fill(stroke((x - 0.7, y + 0.5), (u - 0.7, v), width=1), light)
    p.part(shape(*cone), "siding5", [], "hair0")
p.dots("hair0", (6, 14), (7, 15), (6, 15), (55, 9), (55, 10), (54, 10))

# Ears: long, level, a carpenter's straight edge.
p.part(shape((18, 42, 1), (12, 42), (6, 39.5), (1, 34.5, 1), (9, 32.5), (18, 33, 1)), "skin3",
       [(shape((17, 40), (11, 39), (5, 35.5), (11, 34.5), (17, 35.5)), "skin2")], "skin1")
p.part(shape((46, 42.5, 1), (51, 45), (56, 46), (60.5, 44.5, 1), (57, 38), (52, 33.5), (46, 32, 1)), "skin3",
       [(shape((47, 41), (52, 43), (57, 43.5), (53.5, 37.5), (47, 35)), "skin2")], "skin1")

# Head: long in the jaw, five straight sides.
face = shape((32, 14), (42, 16), (47.5, 23), (48, 35), (45.5, 43), (39, 50.5), (34, 52.5), (29.5, 52.5), (24.5, 50.5), (18.5, 43), (16, 35), (16.5, 23), (22, 16))
p.part(face, "skin3", [
    (shape((15, 15, 1), (38, 15, 1), (40, 24), (37.5, 33), (34, 39), (30, 45), (26, 51, 1), (14, 46, 1)), "skin4"),
    (shape((43, 16, 1), (50, 20, 1), (50, 42, 1), (37, 55, 1), (30, 55, 1), (38, 48), (43.5, 41), (45, 32)), "skin2"),
], "skin1")
# Hair, drawn back smooth and out of the way.
p.part(shape((18, 35, 1), (14.5, 28), (15.5, 18), (23, 12), (33, 10.5), (43, 13), (49, 20), (50, 30), (47, 36, 1), (46, 28), (43, 23), (36, 20.5), (31, 22, 1), (24, 21), (19, 26)), "timber1", [
    (shape((44, 12, 1), (52, 19, 1), (51, 36, 1), (47, 35, 1), (48, 26), (43, 20)), "timber0"),
    (stroke((31, 21), (36, 15.5), (44, 16.5), width=1), "timber0"),
    (stroke((25, 21), (28, 15), (34, 12.5), width=1), "timber0"),
    (shape((17, 21, 1), (20, 16, 1), (25, 13.5, 1), (22, 18, 1), (18, 24, 1)), "timber2"),
], "bark0")
FACE = {"K": "bark1", "b": "timber0", "P": "trim0", "I": "bark2", "i": "bark4", "W": "linen4", "w": "linen3",
        "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "5": "skin5", "F": "fruit3"}
# Brows: one down for sighting, one up.
p.rows(20, 27, FACE, "bbbb....", "bbbbbbbb", "....bbbb")
p.rows(36, 24, FACE, "..bbbbb.", "bbbbbbbb", "bb......")
# Eyes: one narrowed along the plank, the other round.
p.rows(19, 31, FACE, "..33333..", ".KKKKKKKK", "KKWIPPIWK", "..WIPPIW.", "..3333333", "...333...")
p.rows(36, 28, FACE, "..3333...", "..33333..", ".KKKKKKK.", "KWIPPIWWK", ".WIPPIWWK", "..wiiww..", "...222...")
p.dots("linen4", (23, 33), (39, 31))
# Nose: narrow, with a square end.
p.rows(29, 32, FACE, "..42..", "..42..", "..42..", "..42..", "..442.", ".4552.", ".45532", "344332", "212212")
# Mouth: level, the joke in one corner.
p.rows(26, 44, FACE, "..........1", "1.......11.", ".11111111..", "...FFFF....", "....33.....")
p.save("tilda")

"""Odette, the store keeper (docs/portrait-sheets/odette.md)."""
from paintbox import Portrait, oval, shape, stroke, tilt

p = Portrait()

# Neck, shirt, collar, apron straps and the top edge of its bib.
p.part(shape((25, 46, 1), (41, 46, 1), (42, 56), (44, 60, 1), (22, 60, 1), (25, 55)), "skin4",
       [(shape((23, 46, 1), (43, 46, 1), (43, 56), (35, 58), (26, 54)), "skin3")], "skin1")
shirt = shape((10, 64, 1), (12, 59), (18, 55), (26, 53, 1), (32, 60, 1), (40, 53, 1), (48, 55), (54, 59), (56, 64, 1))
p.part(shirt, "fruit2", [
    (shape((41, 53, 1), (57, 54, 1), (58, 65, 1), (48, 65, 1), (46, 59)), "fruit1"),
    (stroke((14, 60), (18, 57), (24, 55), width=2), "fruit3"),
], "fruit0")
p.part(shape((16, 55, 1), (21, 54, 1), (25, 62, 1), (42, 62, 1), (45, 54, 1), (50, 56, 1), (48, 65, 1), (20, 65, 1)), "cream3", [
    (shape((16, 55, 1), (19, 54, 1), (23, 62, 1), (23, 65, 1), (20, 65, 1)), "cream4"),
    (shape((40, 53, 1), (52, 54, 1), (50, 66, 1), (38, 66, 1)), "cream2"),
], "cream1")
p.part(shape((22, 54, 1), (25, 51, 1), (33, 58, 1), (28, 62, 1)), "fruit3", [], "fruit0")
p.part(shape((42, 50, 1), (45, 53, 1), (40, 60, 1), (33, 58, 1)), "fruit2", [], "fruit0")

with tilt(6, 33, 52):  # the head leans, weighing you up
    # The bun, low on the back of the crown: a coil wound round itself.
    p.part(oval(42, 14, 8, 7.5), "bark3", [
        (shape((44, 5, 1), (52, 8, 1), (52, 24, 1), (40, 24, 1), (46, 18), (47, 12)), "soil2"),
        (stroke((36, 16), (36.5, 11), (42, 8.5), (46, 11), (45, 15.5), (41, 16), width=1), "soil2"),
        (stroke((36, 11), (39, 8), (43, 7.5), width=1.6), "dirt1"),
        (stroke((40, 13), (43, 11.5), width=1.4), "dirt1"),
    ], "hair0", "hair1")
    # Ears: long soft leaves; the far one a little shorter and lower.
    p.part(shape((18, 42, 1), (11, 39), (6, 34), (2, 27, 1), (10, 28), (18, 33, 1)), "skin5",
           [(shape((17, 39), (11, 36), (6, 31), (12, 31), (17, 35)), "skin3")], "skin1", "skin2")
    p.part(shape((47, 41, 1), (53, 38), (57, 34), (61, 28, 1), (54, 28), (47, 32, 1)), "skin4",
           [(shape((48, 38), (53, 35), (57, 31), (53, 31), (48, 34)), "skin3")], "skin1", "skin2")
    # Head: full cheeks over a firm chin.
    face = shape((32, 14), (41, 17), (47, 25), (48, 35), (47.5, 42), (44.5, 48), (38, 52.5), (29, 53), (21.5, 50), (16.5, 43), (15, 35), (16.5, 26), (22, 18))
    p.part(face, "skin5", [
        (shape((41, 16, 1), (50, 20, 1), (50, 44, 1), (38, 55, 1), (31, 55, 1), (38, 50), (41, 45), (44, 40), (45, 33), (43, 25)), "skin4"),
        (shape((48, 38, 1), (50, 38, 1), (47, 48, 1), (38, 54, 1), (33, 54, 1), (42, 49), (46, 43)), "skin3"),
    ], "skin1", "skin2")
    # Hair, swept back off the brow from a side part.
    hair = shape((15, 36, 1), (13.5, 28), (16, 20), (23, 14.5), (32, 13), (42, 15), (49, 22), (50, 30), (48.5, 37, 1),
                 (46.5, 31), (44, 26), (38, 22.5), (28, 21.5, 1), (22, 24), (17.5, 30))
    p.part(hair, "bark3", [
        (shape((42, 13, 1), (53, 18, 1), (52, 38, 1), (47, 36, 1), (47, 28), (41, 21)), "soil2"),
        (stroke((28, 21), (33, 17.5), (42, 18), width=1), "soil2"),
        (stroke((36, 21), (43, 21.5), (48, 28), width=1), "hair1"),
        (stroke((27, 21), (20, 24), (16, 31), width=1), "soil2"),
        (stroke((17, 26), (21, 19), (28, 16), width=2.2), "dirt1"),
        (stroke((33, 15), (39, 16), width=1.4), "dirt1"),
        (stroke((20, 19), (24, 16.5), width=1), "dirt2"),
    ], "hair0", "hair1")
    # The lost pencil, down through the bun and out over the hair.
    bun = oval(42, 14, 5.5, 5.5)
    p.fill(stroke((55, 7), (44, 13), width=3), "hair0", ~bun)
    p.fill(stroke((53, 8), (44, 13), width=1), "gold3", ~bun)
    p.fill(stroke((55, 7), (54, 7.5), width=1), "cloth4")
p.dots("hair0", (42, 17), (41, 18), (40, 18), (39, 19), (38, 19), (37, 20), (36, 20), (34, 20))
p.dots("gold3", (42, 16), (41, 17), (40, 17), (39, 18), (38, 18), (37, 19))
p.dots("cream3", (36, 19), (35, 20))

FACE = {"K": "hair0", "k": "hair1", "b": "soil2", "B": "soil3", "O": "soil4", "W": "linen4", "w": "linen3", "v": "linen2",
        "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "5": "skin5", "R": "fruit3", "p": "cloth5", "m": "cream4"}
# Brows: one up, one flat.
p.rows(22, 24, FACE, "..kbbbb.", ".kbbbbbb", "kbb.....")
p.rows(39, 29, FACE, "bbbbbbk.", ".bbbbbkk")
# Eyes: lids half a thought lower than wide awake.
p.rows(21, 29, FACE, "..33333..", ".KKKKKKK.", "KKWBKKBWK", "K.WBKKBW.", "..wOBBOw.", "...3333..", ".33......")
p.rows(38, 32, FACE, ".33333...", ".KKKKKKK.", "KWBKKBWKK", ".WBKKBW.K", ".wOBBOv..", "..3333...", "......33.")
p.dots("linen4", (24, 31), (40, 34))
# Nose, freckles, cheeks, ear studs.
p.rows(31, 35, FACE, "..4.", "..4.", "..4.", "m..4", "m..34", "3..23", ".323.")
p.dots("skin3", (25, 38), (27, 37), (28, 39), (39, 40), (41, 39), (43, 41))
p.rows(20, 39, FACE, ".444.", "44444", ".444.")
p.rows(40, 41, FACE, ".4444", "44444", ".4444")
# Mouth: level, then up at one corner.
p.rows(25, 43, FACE, "..........1", "1111....11.", "...R1111R..", "....RRRR...", ".....333...")
p.save("odette")

"""Odette, the store keeper (docs/portrait-sheets/odette.md)."""
from paintbox import Portrait, oval, shape, stroke

p = Portrait()

# Neck, shirt, collar and apron straps.
p.part(shape((24, 46, 1), (41, 46, 1), (42, 56), (44, 60, 1), (22, 60, 1), (24, 55)), "skin4",
       [(shape((24, 46, 1), (42, 46, 1), (42, 55), (34, 57), (26, 53)), "skin3")], "skin1")
shirt = shape((10, 64, 1), (12, 59), (18, 55), (26, 53, 1), (32, 60, 1), (39, 53, 1), (47, 55), (53, 59), (55, 64, 1))
p.part(shirt, "fruit2", [
    (shape((40, 53, 1), (56, 54, 1), (57, 65, 1), (47, 65, 1), (45, 59)), "fruit1"),
    (stroke((14, 60), (18, 57), (24, 55), width=2), "fruit3"),
], "fruit0")
for strap, shade in [(shape((17, 55, 1), (22, 54, 1), (25, 64, 1), (19, 64, 1)), "cream3"),
                     (shape((43, 54, 1), (48, 55, 1), (47, 64, 1), (41, 64, 1)), "cream2")]:
    p.part(strap, shade, [(shape((17, 55, 1), (20, 54, 1), (22, 64, 1), (19, 64, 1)), "cream4")], "cream1")
p.part(shape((23, 53, 1), (26, 51, 1), (33, 59, 1), (28, 63, 1)), "fruit3", [], "fruit0")
p.part(shape((41, 51, 1), (43, 53, 1), (38, 63, 1), (33, 59, 1)), "fruit2", [], "fruit0")

# The lost pencil, stuck through the bun: its two ends show.
p.part(shape((23, 9, 1), (51, 1, 1), (53, 4, 1), (24, 12, 1), (20, 12, 1)), "gold2",
       [(stroke((22, 11), (52, 2.5), width=1), "gold3"), (shape((50, 0, 1), (54, 0, 1), (54, 6, 1), (50, 5, 1)), "cloth4")], "hair0")
p.dots("cream3", (22, 10), (23, 10))

# Bun, behind the head: a coil of hair, wound round itself.
p.part(oval(37, 9.5, 9, 8.5), "hair3", [
    (shape((40, 0, 1), (48, 4, 1), (48, 18, 1), (32, 18, 1), (42, 13), (44, 8)), "hair2"),
    (stroke((30, 12), (31, 6), (37, 3), (42, 6), (41, 11), (36, 12), width=1), "hair2"),
    (stroke((43, 7), (42.5, 11), (38, 14), width=1), "hair1"),
    (stroke((30, 9), (32, 5.5), (36, 3.5), width=1.6), "hair4"),
    (stroke((34, 9), (36, 6.5), (39, 7), width=1.6), "hair4"),
    (stroke((32, 5), (34, 3.6), width=1), "hair5"),
], "hair0", "hair1")

# Ears: long soft leaves, out and a little up.
for ear, inner, base in [
    (shape((19, 42, 1), (12, 39), (6, 34), (2, 27, 1), (10, 28), (19, 33, 1)), shape((18, 39), (11, 36), (6, 31), (12, 31), (18, 35)), "skin5"),
    (shape((45, 42, 1), (52, 39), (58, 34), (62, 27, 1), (54, 28), (45, 33, 1)), shape((46, 39), (53, 36), (58, 31), (52, 31), (46, 35)), "skin4"),
]:
    p.part(ear, base, [(inner, "skin3")], "skin1", "skin2")

# Head: round, full cheeks, a small firm chin.
face = shape((31, 13), (41, 16), (47, 25), (49, 36), (48, 43), (43, 49.5), (34, 53), (27, 52.5), (19, 48), (15, 40), (16, 28), (21, 17))
p.part(face, "skin5", [
    (shape((40, 16, 1), (50, 20, 1), (51, 46), (40, 54, 1), (28, 54, 1), (36, 50), (43, 45), (45, 36), (43, 26)), "skin4"),
    (shape((49, 38, 1), (51, 38, 1), (50, 48, 1), (40, 54, 1), (31, 54, 1), (40, 50), (46, 45)), "skin3"),
], "skin1", "skin2")

# Hair, swept back off the brow from a side part.
hair = shape((15, 36, 1), (13, 27), (16, 18), (24, 12), (34, 10), (44, 13), (50, 21), (51, 30), (49, 37, 1),
             (47, 31), (45, 26), (38, 22), (28, 21, 1), (22, 24), (18, 30))
p.part(hair, "hair3", [
    (shape((42, 11, 1), (53, 18, 1), (52, 38, 1), (47, 36, 1), (47, 27), (42, 20)), "hair2"),
    (stroke((28, 20), (33, 16), (42, 16), width=1), "hair2"),
    (stroke((36, 20), (43, 20), (48, 26), width=1), "hair1"),
    (stroke((27, 20), (20, 23), (16, 30), width=1), "hair2"),
    (stroke((17, 24), (21, 17), (28, 14), width=2), "hair4"),
    (stroke((33, 13), (39, 13), (43, 15), width=1.4), "hair4"),
    (stroke((20, 17), (24, 14.5), width=1), "hair5"),
], "hair0", "hair1")
# Loose strands: the bun is quick work.
p.fill(stroke((16, 36), (15.5, 40), (17, 43), width=1), "hair2")

FACE = {"K": "hair0", "k": "hair1", "b": "hair2", "B": "soil3", "O": "soil4", "o": "hair4", "W": "linen4", "w": "linen3", "v": "linen2",
        "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "5": "skin5", "R": "fruit3", "r": "fruit2", "p": "cloth5", "m": "cream4"}
# Brows: quick, the left one a touch higher.
p.rows(19, 26, FACE, "....kbbb..", "..kkb..bb.", ".kk.......")
p.rows(34, 27, FACE, "..bbbkk...", "bbb...bkk.")
# Eyes.
p.rows(18, 31, FACE, "...KKKKK..", ".KKKKKKKK.", "KKWBKKBWK.", "K.WBKKBWv.", "..wOBBOw..", "..3wOOw3..", "...3333...")
p.rows(34, 31, FACE, "..KKKKK...", ".KKKKKKKK.", ".KWBKKBWKK", ".vWBKKBw.K", "..wOBBOv..", "..3vOOv3..", "...3333...")
p.dots("linen4", (21, 33), (37, 33))
# Ear studs.
p.dots("gold3", (12, 37), (52, 37))
p.dots("gold1", (12, 38), (52, 38))
# Nose, freckles, cheeks, mouth.
p.rows(28, 35, FACE, "..4.", "..44", ".m.4", "mm.434", ".5.323", ".32.23", "..333.")
p.dots("skin3", (21, 40), (23, 39), (25, 40), (36, 40), (38, 39), (40, 40))
p.rows(17, 41, FACE, ".44444.", ".4ppp4.", "..444..")
p.rows(40, 41, FACE, "4444..", "4ppp4.", ".444..")
p.dots("skin3", (34, 45), (23, 46))
p.rows(24, 44, FACE, ".........1", "111....11.", "..R1111R..", "...RRRR...", "....333...")
p.save("odette")

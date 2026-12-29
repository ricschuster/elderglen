"""Bramwell, the smith (docs/portrait-sheets/bramwell.md)."""
from paintbox import Portrait, moved, shape, stroke

p = Portrait()

# Neck: short and thick. Shirt, one collar point tucked under a strap, and the leather apron's straps.
p.part(shape((21, 46, 1), (45, 46, 1), (48, 60, 1), (18, 60, 1)), "skin3",
       [(shape((20, 46, 1), (47, 46, 1), (48, 58, 1), (32, 59), (22, 55)), "skin2")], "skin0", "skin1")
p.part(shape((3, 64, 1), (5, 58), (12, 54), (21, 53, 1), (31, 59, 1), (45, 53, 1), (54, 55), (60, 59), (62, 64, 1)), "wool2", [
    (shape((46, 53, 1), (62, 54, 1), (64, 65, 1), (54, 65, 1), (52, 59)), "wool1"),
    (stroke((7, 60), (12, 56.5), (19, 55), width=2), "wool3"),
], "wool0")
p.part(shape((20, 52, 1), (23, 51, 1), (31, 59, 1), (26, 63, 1)), "wool3", [], "wool0")
p.part(shape((47, 51, 1), (44, 52, 1), (31, 59, 1), (37, 64, 1)), "wool2", [], "wool0")
p.part(shape((10, 54, 1), (16, 53, 1), (20, 64, 1), (13, 64, 1)), "bark4", [], "bark1")
p.part(shape((49, 53, 1), (56, 55, 1), (54, 64, 1), (46, 64, 1)), "bark3", [], "bark1")

# Ears: long and thick, the tips drooping; the far one narrower.
p.part(shape((18, 43.4, 1), (12, 43.4), (7, 42.4), (4, 40.5, 1), (8, 35.5), (13, 32.5), (18, 33, 1)), "skin3", [
    (shape((17, 41), (12, 41), (8, 39.5), (12, 36), (17, 35.5)), "skin2"),
    (stroke((8, 39), (12, 35), (17, 35), width=1), "skin1"),
], "skin0", "skin1")
p.part(shape((46, 44.6, 1), (52, 44.6), (57, 43.6), (61, 41.5, 1), (58, 35), (53, 31), (46, 31, 1)), "skin3", [
    (shape((47, 42), (52, 42.5), (57, 40.5), (54, 35.5), (47, 34.5)), "skin2"),
    (stroke((56, 38), (53, 34.5), (48, 34), width=1), "skin1"),
], "skin0", "skin1")

p.dots("skin3", (11, 42), (12, 42), (13, 42), (14, 42))
p.dots("skin0", (11, 43), (12, 43), (13, 43), (14, 43))

# Head: a block, broad at the jaw.
face = shape((32, 13), (42, 15), (48, 22), (49, 34), (49, 43), (44, 50), (36, 53), (28, 53), (20, 50), (15, 43), (15, 34), (16, 23), (22, 15))
p.part(face, "skin3", [
    (shape((18, 22, 1), (30, 17, 1), (38, 21), (34, 27), (18, 29)), "skin4"),
    (shape((42, 16, 1), (51, 20, 1), (51, 46, 1), (40, 54, 1), (28, 54, 1), (38, 50), (44, 44), (45, 34), (44, 26)), "skin2"),
], "skin0", "skin1")
# Stubble over jaw and lip.
beard = shape((14, 34, 1), (18, 36, 1), (20, 42), (25, 45), (28, 42, 1), (38, 42, 1), (41, 45), (45, 42), (47, 36, 1), (51, 34, 1), (50, 48, 1), (40, 54, 1), (26, 54, 1), (15, 48, 1))
p.fill(beard, "paint4", face)
p.fill(shape((44, 40, 1), (51, 38, 1), (51, 48, 1), (40, 54, 1), (30, 54, 1), (40, 49)), "paint3", face & beard)
edge = face & ~shape((32, 14), (41, 16), (47, 23), (48, 34), (48, 43), (43, 49), (36, 52), (28, 52), (21, 49), (16, 43), (16, 34), (17, 23), (23, 16))
p.fill(edge, "skin0")

# Hair: cropped to the skull, no thicker than a shadow, thinning into the temples.
hair = face & ~shape((17, 40, 1), (17, 27), (19, 22.5), (24, 20), (33, 18.5), (42, 20), (46, 23), (47.5, 28), (47.5, 40, 1)) & ~shape((0, 31, 1), (64, 31, 1), (64, 64, 1), (0, 64, 1))
p.part(hair, "wool0", [
    (shape((15, 26, 1), (16, 18), (24, 13, 1), (35, 13, 1), (31, 17), (22, 19), (18, 25, 1)), "wool1"),
])
p.fill(face & ~shape((32, 14), (41, 16), (47, 23), (48, 34), (32, 60, 1), (16, 34), (17, 23), (23, 16)), "bark0", hair)
# Its edge against the brow is stubble, not a line.
soft = hair & moved(~hair & face, 0, -1)
p.fill(soft, "wool1")
p.dots("skin3", (18, 25), (18, 24), (19, 23), (24, 20), (25, 20), (26, 19))
p.dots("skin2", (38, 19), (39, 19), (40, 19), (44, 22), (45, 23), (17, 28), (17, 29), (46, 28), (47, 29))

FACE = {"K": "bark0", "k": "wool0", "e": "wool1", "B": "trim3", "O": "bark3", "W": "linen4", "w": "linen3",
        "0": "skin0", "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "5": "skin5"}
# Heavy brows, level and low, clear of the temples.
p.rows(19, 27, FACE, ".ekkkkkk..", "ekkkkkkkkk.", "kkkkkkkkkkk", "ekkkkkkkkkk")
p.rows(35, 28, FACE, ".kkkkkkkk..", "kkkkkkkkkkk", "kkkkkkkkkkk", "kkkkkkkkke.")
# Eyes: narrowed, the lower lids pushed up.
p.rows(17, 32, FACE, "..1KKKKKKK.", ".1KWBKKKBWK", "..12BKKB2..", "...2222....", "..444444...")
p.rows(36, 32, FACE, ".KKKKKKK1..", "KWBKKKBWK1.", "..2BKKB21..", "....2222...", "...33333...")
p.dots("linen4", (21, 33), (39, 33))
# Nose: a round knob, turned a little aside.
p.rows(26, 31, FACE, "...3432...", "...3432...", "...4442...", "..34442...", "..344432..", ".34554322.", ".355543322", "2345543322", "2334433221", "1233333221", ".112222111", "...1111...")
# Mouth: a short level line; the chin drawn back over a fold.
p.rows(25, 45, FACE, "..........1", "1111111111.", "...22222...", "...333333..")
p.fill(stroke((23, 54), (32, 56.5), (42, 54), width=1), "skin1")
p.save("bramwell")

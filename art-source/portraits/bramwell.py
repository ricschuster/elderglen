"""Bramwell, the smith (docs/portrait-sheets/bramwell.md)."""
from paintbox import Portrait, moved, shape, stroke

p = Portrait()

# Neck: short and thick. Shirt and leather apron with its straps.
p.part(shape((21, 46, 1), (45, 46, 1), (48, 60, 1), (18, 60, 1)), "skin3",
       [(shape((20, 46, 1), (47, 46, 1), (48, 58, 1), (32, 59), (22, 55)), "skin2")], "skin0", "skin1")
p.part(shape((4, 64, 1), (6, 58), (13, 54), (22, 53, 1), (33, 60, 1), (45, 53, 1), (54, 54), (60, 58), (62, 64, 1)), "wool2", [
    (shape((46, 53, 1), (62, 54, 1), (64, 65, 1), (54, 65, 1), (52, 59)), "wool1"),
    (stroke((8, 60), (13, 56.5), (20, 55), width=2), "wool3"),
], "wool0")
p.part(shape((21, 52, 1), (24, 52, 1), (34, 60, 1), (30, 64, 1)), "wool3", [], "wool0")
p.part(shape((46, 52, 1), (43, 52, 1), (34, 60, 1), (37, 64, 1)), "wool2", [], "wool0")
for strap, base in [(shape((11, 54, 1), (17, 53, 1), (22, 64, 1), (15, 64, 1)), "bark4"),
                    (shape((50, 53, 1), (56, 54, 1), (52, 64, 1), (45, 64, 1)), "bark3")]:
    p.part(strap, base, [], "bark1")

# Ears: long and thick, the tips drooping.
for ear, inner in [
    (shape((18, 45, 1), (11, 44), (5, 41), (0, 37.5, 1), (6, 34), (11, 31), (18, 32, 1)), shape((17, 41), (11, 41), (5, 38), (11, 34), (17, 35))),
    (shape((46, 45, 1), (53, 44), (59, 41), (64, 37.5, 1), (58, 34), (53, 31), (46, 32, 1)), shape((47, 41), (53, 41), (59, 38), (53, 34), (47, 35))),
]:
    p.part(ear, "skin3", [(inner, "skin2")], "skin0", "skin1")

# Head: a block, broad at the jaw, the chin drawn back.
face = shape((32, 14), (42, 16), (48, 23), (49, 34), (49, 43), (44, 50), (36, 53), (28, 53), (20, 50), (15, 43), (15, 34), (16, 23), (22, 16))
p.part(face, "skin3", [
    (shape((18, 22, 1), (30, 17, 1), (38, 21), (34, 27), (18, 29)), "skin4"),
    (shape((42, 16, 1), (51, 20, 1), (51, 46, 1), (40, 54, 1), (28, 54, 1), (38, 50), (44, 44), (45, 34), (44, 26)), "skin2"),
], "skin0", "skin1")
# Stubble over jaw and lip.
beard = shape((14, 34, 1), (18, 36, 1), (20, 42), (25, 45), (28, 42, 1), (38, 42, 1), (41, 45), (45, 42), (47, 36, 1), (51, 34, 1), (50, 48, 1), (40, 54, 1), (26, 54, 1), (15, 48, 1))
p.fill(beard, "paint4", face)
p.fill(shape((44, 40, 1), (51, 38, 1), (51, 48, 1), (40, 54, 1), (30, 54, 1), (40, 49)), "paint3", face & beard)
edge = face & ~shape((32, 15), (41, 17), (47, 23), (48, 34), (48, 43), (43, 49), (36, 52), (28, 52), (21, 49), (16, 43), (16, 34), (17, 23), (23, 17))
p.fill(edge, "skin0")

# Hair: cropped to a shadow, a square hairline.
hair = shape((14, 34, 1), (13, 25), (17, 16), (25, 11), (34, 10), (43, 13), (50, 20), (51, 28), (50, 34, 1),
             (47, 30, 1), (46, 24), (43, 21, 1), (34, 20), (23, 21, 1), (18, 25), (17, 31, 1))
p.part(hair, "wool0", [
    (stroke((17, 21), (22, 15), (30, 13), width=2.6), "wool1"),
    (stroke((21, 16), (27, 13.5), width=1), "wool2"),
], "bark0")
# The hairline is a soft edge: cropped too close to throw a line.
p.fill(moved(hair, 0, 1) & ~hair & face, "roof3")
p.fill(hair & moved(~hair, 0, -1) & face & ~shape((12, 26, 1), (52, 26, 1), (52, 40, 1), (12, 40, 1)), "wool1")

FACE = {"K": "bark0", "k": "wool0", "e": "wool1", "B": "trim3", "O": "bark3", "W": "linen4", "w": "linen3", "v": "linen2",
        "0": "skin0", "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "5": "skin5", "P": "paint3", "p": "paint4"}
# Heavy brows, level and low over narrowed eyes.
p.rows(17, 27, FACE, "...ekkkkkkk..", ".eekkkkkkkkk.", "ekkkkkkkkkkkk", "kkkkkkkkkkkkk", "kk.........1.")
p.rows(35, 27, FACE, "..kkkkkkkk...", ".kkkkkkkkkkk.", "kkkkkkkkkkkkk", "kkkkkkkkkkkkk", ".1.........kk")
p.rows(18, 32, FACE, ".2KKKKKKK2.", "1KWWBKKBWK1", ".12wOBBOw2.", "...222222..", "..4444433..")
p.rows(36, 32, FACE, ".2KKKKKKK2.", "1KWBKKBWWK1", ".2wOBBOw21.", "..222222...", "..3333322..")
p.dots("linen4", (22, 33), (39, 33))
# Nose: a round knob.
p.rows(27, 31, FACE, "...3432...", "...3432...", "...4442...", "...4442...", "..344432..", ".34554322.", ".355543322", "2345443322", "2334433221", "1233333221", ".112222111", "...1111...")
# Mouth: a short level line; the chin drawn back over a fold.
p.rows(26, 45, FACE, "..........1", "1111111111.", "...22222...", "...333333..")
p.fill(stroke((23, 54), (32, 56.5), (42, 54), width=1), "skin1")
p.save("bramwell")

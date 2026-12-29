"""Dilly, the animal keeper (docs/portrait-sheets/dilly.md)."""
from paintbox import Portrait, oval, shape, stroke

p = Portrait()

# Neck, leaf green shirt, overall straps.
p.part(shape((26, 45, 1), (39, 45, 1), (40, 58, 1), (25, 58, 1)), "skin3", [(shape((25, 45, 1), (40, 45, 1), (40, 58, 1), (34, 57), (26, 52)), "skin2")], "skin1")
p.part(shape((11, 64, 1), (13, 59), (20, 55.5), (26, 54, 1), (32, 57.5), (39, 54, 1), (46, 56), (52, 60), (54, 64, 1)), "leaf4", [
    (shape((40, 53, 1), (56, 54, 1), (56, 65, 1), (45, 65, 1), (43, 59)), "leaf3"),
    (stroke((21, 57), (26, 55.5), width=1.6), "leaf5"),
], "leaf1")
p.part(shape((21, 55, 1), (25, 54, 1), (28, 61, 1), (39, 61, 1), (41, 54, 1), (45, 56, 1), (44, 65, 1), (22, 65, 1)), "wool2",
       [(shape((36, 53, 1), (47, 53, 1), (47, 66, 1), (36, 66, 1)), "wool1")], "wool0")

# Ears: long and low, listening.
p.part(shape((19, 41, 1), (13, 42), (7, 41.5), (2, 38, 1), (7, 33.5), (13, 31.5), (19, 32, 1)), "skin3",
       [(shape((18, 39), (12, 39.5), (6, 38), (12, 34.5), (18, 35)), "skin2")], "skin1", "skin2")
p.part(shape((46, 40, 1), (52, 41), (57, 39), (61, 34.5, 1), (56, 31.5), (51, 30.5), (46, 32, 1)), "skin3",
       [(shape((47, 38), (52, 38.5), (58, 35), (52, 33.5), (47, 35)), "skin2")], "skin1")

# Head: a heart, wide across the brow, small in the chin.
face = shape((32, 14), (41, 16), (47, 23), (48, 33), (46, 41), (40.5, 48), (34, 52), (29.5, 52), (23.5, 48), (18, 41.5), (16, 33), (17, 23), (23, 16))
p.part(face, "skin3", [
    (shape((16, 14, 1), (38, 14, 1), (40, 23), (37.5, 32), (33, 38), (29, 44), (24, 50, 1), (14, 46, 1)), "skin4"),
    (shape((43, 18, 1), (50, 24, 1), (50, 40, 1), (35, 54, 1), (29, 54, 1), (38, 48), (43.5, 41), (45, 32)), "skin2"),
], "skin1")

# Hair: parted, looped back over the ears into two braids.
def braid(turns, base, shade, light, dark):
    for n, (x, y, rx, ry) in enumerate(turns):
        p.part(oval(x, y, rx, ry), base, [
            (shape((x, y - ry, 1), (x + rx, y - ry, 1), (x + rx, y + ry, 1), (x - rx / 2, y + ry, 1), (x + rx / 4, y)), shade),
            (stroke((x - rx / 2, y - ry / 4), (x, y - ry / 2), width=1), light),
        ], dark)

p.part(shape((29, 11, 1), (21, 12), (15, 18), (13, 27), (14, 37), (17, 41, 1), (18.5, 33), (20, 27), (24, 22), (29, 17, 1)), "gold1", [
    (stroke((28, 14), (20, 20), (16, 31), width=1.4), "gold0"),
    (stroke((17, 21), (21, 15), (25, 13), width=1.6), "amber3"),
], "bark2")
p.part(shape((28, 11, 1), (38, 10.5), (46, 15), (50, 24), (50, 35), (47.5, 40, 1), (46, 33), (45, 27), (40, 22), (28, 17, 1)), "gold1", [
    (shape((45, 13, 1), (52, 20, 1), (52, 42, 1), (47, 40, 1), (48, 28)), "gold0"),
    (stroke((31, 14), (40, 17), (47, 28), width=1.4), "gold0"),
], "bark2")
braid([(14.5, 41.5, 3.5, 3.5), (13, 47, 4.5, 4), (11, 52.5, 4.5, 4), (13, 58, 4.5, 4)], "gold1", "gold0", "amber3", "bark2")
braid([(49.5, 40.5, 3.5, 3.5), (51, 46, 4, 4), (53, 51.5, 4.5, 4), (51, 57, 4.5, 4)], "gold1", "gold0", "gold1", "bark2")
FACE = {"K": "bark1", "b": "bark3", "P": "leaf1", "I": "needle3", "i": "needle4", "W": "linen4", "w": "linen3",
        "1": "skin1", "2": "skin2", "3": "skin3", "4": "skin4", "F": "fruit3", "0": "skin0", "5": "skin5"}
# Brows: both up, one more than the other.
p.rows(21, 24, FACE, "...bbbb.", ".bbbbbbb", "bb......")
p.rows(36, 25, FACE, ".bbbb...", "bbbbbbb.", "......bb")
# Eyes: round, slid off to the side.
p.rows(19, 29, FACE, "...3333...", "..KKKKKK..", "KKWWIPPIWK", "..WWIPPIW.", "..wwwiiw..", "...3333...")
p.rows(35, 29, FACE, "..2222....", ".KKKKKKK..", "KWWWIPPIK.", ".WWWIPPIWK", "..wwwiiw..", "...2222...")
p.dots("linen4", (23, 31), (39, 31))
# A short nose, turned up.
p.rows(29, 33, FACE, "..43..", "..43..", "..433.", ".5533.", ".55332", "244332", ".12212")
# Mouth: parted on a word that has not come.
p.rows(28, 43, FACE, "........", "1111111.", ".00000..", "..FFF...", "..222...")
p.idx[30, 51] = p.idx[0, 0]
# Straw.
p.fill(stroke((10, 51), (15, 54), width=1), "gold3")
p.save("dilly")

"""Walter, retired (docs/portrait-sheets/walter.md)."""
from folk import collar, ear, head, key, neck, shirt, vest
from paintbox import Portrait, shape, stroke

p = Portrait()
KHAKI = ("cream0", "cream1", "siding4", "siding5")
GREY = ("stone2", "stone3", "stone4", "silver5")
neck(p, "warm", 26, 40)
shirt(p, KHAKI, 10, 56, 59)
vest(p, ("bark1", "timber1", "timber2", "wool3"), 16, 50)
collar(p, KHAKI)
ear(p, "warm", [(20, 43, 1), (10, 42), (1, 34, 1), (8, 30.5), (20, 31, 1)], [(15, 40), (10, 39), (5, 34.5), (9, 33), (15, 34)])
ear(p, "warm", [(45, 43, 1), (55, 42), (63, 34, 1), (57, 30.5), (45, 31, 1)], [(50, 40), (55, 39), (60, 34.5), (56, 33), (50, 34)])
head(p, "warm", [(32, 9.5), (41, 11.5), (47, 19), (48.5, 29), (48, 38), (45, 46), (39, 51.8), (34, 53), (30, 53), (25, 51.8), (19, 46), (16.5, 38), (16, 29), (17.5, 19), (23, 11.5)])
# A fringe of hair, low round the back.
p.part(shape((18.5, 21, 1), (14, 25), (13, 32), (15, 40, 1), (18, 37, 1), (19, 31, 1), (18, 27)), GREY[2], [(stroke((15, 27), (15, 34), width=1.4), GREY[3])], GREY[0])
p.part(shape((46.5, 21, 1), (51, 25), (52, 32), (50, 40, 1), (47, 37, 1), (46, 31, 1), (47, 27)), GREY[1], [], GREY[0])
p.fill(shape((21, 18), (26, 13), (32, 12.5), (27, 16.5), (22, 22)), "skin5")
FACE = key("warm", "bark1", "trim0", "bark2", "bark4", "stone3", e="stone4", g="gold1", G="gold3")
# Brows: a hedge apiece, laid flat.
p.rows(18, 25, FACE, "..eeeeeee.", "eeeeeeeeeB", "BeBeeBBBBB", "B..BB.....")
p.rows(36, 25, FACE, ".eeeeeee..", "Beeeeeeeee", "BBBBBeeBeB", ".....BB..B")
# Eyes: half shut, giving away nothing.
p.rows(20, 30, FACE, ".mmmmmm.", "mmmmmmmm", "KKKKKKKK", ".IPPIWw.", ".wiiww..", "..mmmm..")
p.rows(36, 30, FACE, ".mmmmmm.", "mmmmmmmm", "KKKKKKKK", ".wIPPIW.", "..wiiww.", "..mmmm..")
p.dots("linen4", (22, 33), (39, 33))
p.rows(27, 31, FACE, "....hm...", "....hm...", "...hhm...", "...hhbm..", "..hhhbm..", ".hhhbbmm.", ".hhhbbbms", ".mbbbbmms", "..smssms.")
# Spectacles, pushed down the nose to look over.
for x in (18, 34):
    p.rows(x, 36, FACE, "g...........", "g..........g", ".g........g.", "..gggggggg..")
p.dots("gold1", (30, 36), (33, 36), (17, 35), (16, 35), (47, 35), (48, 35))
p.dots("gold3", (18, 37), (34, 37), (21, 39), (37, 39))
p.rows(26, 45, FACE, "ddddddddddd", "...FFFFF...", "....mmm....")
p.save("walter")

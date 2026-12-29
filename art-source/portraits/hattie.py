"""Hattie, the inn keeper (docs/portrait-sheets/hattie.md)."""
from folk import bib, ear, head, key, neck, shirt
from paintbox import Portrait, oval, shape, stroke

p = Portrait()
neck(p, "warm", 24, 41)
shirt(p, ("cloth0", "cloth0", "cloth1", "cloth2"), 6, 59, 59, (24, 41))
bib(p, ("cream1", "cream2", "cream3", "cream4"), 14, 51)
ear(p, "warm", [(18, 42, 1), (9, 40.5), (2, 34, 1), (8, 31), (18, 32, 1)], [(14, 39.5), (9, 38), (5, 34), (9, 33.5), (14, 35)])
ear(p, "warm", [(47, 42, 1), (56, 41.5), (63, 36.5, 1), (57, 32), (47, 32, 1)], [(51, 39.5), (56, 39), (60, 36.5), (56, 34.5), (51, 35)])
head(p, "warm", [(32, 14), (43, 16), (49, 24), (50.5, 34), (49, 43), (43, 50), (36, 53.2), (28, 53.2), (21, 50), (15.5, 43), (14, 34), (15.5, 24), (21, 16)])
# Hair drawn up under a braid that rings the head.
p.part(shape((14, 35, 1), (12, 26), (15, 17), (22, 11), (32, 9), (43, 11), (50, 17), (52.5, 26), (50.5, 35, 1), (48.5, 28), (44, 22.5), (36, 20), (31, 22, 1), (25, 21), (18, 25), (16.5, 30)), "amber1", [
    (stroke((31, 21), (27, 16), (22, 15), width=1), "amber0"),
    (stroke((18, 24), (20, 19), width=1.4), "amber2"),
], "amber0")
beads = [(13, 24.5), (15.5, 18.5), (20, 13.5), (26, 10.5), (32.5, 9.2), (39, 10.2), (45, 13), (49.8, 17.8), (52, 24)]
braid = oval(*beads[0], 4, 4)
for x, y in beads[1:]:
    braid = braid | oval(x, y, 4.6, 4.2)
p.part(braid, "amber2", [], "amber0")
for n, ((x, y), (u, v)) in enumerate(zip(beads, beads[1:])):
    mx, my, dx, dy = (x + u) / 2, (y + v) / 2, (u - x) / 2, (v - y) / 2
    # Each strand crosses the braid on a slant; the next one tucks under it.
    p.fill(stroke((mx + dy * 1.3 + dx * 0.7, my - dx * 1.3 + dy * 0.7), (mx, my), (mx - dy * 1.3 - dx * 0.7, my + dx * 1.3 - dy * 0.7), width=1), "amber0", braid)
    if n < 6:
        p.fill(stroke((x + dy * 0.6 - dx * 0.3, y - dx * 0.6 - dy * 0.3), (x + dy * 0.5 + dx * 0.4, y - dx * 0.5 + dy * 0.4), width=1.6), "amber3", braid)
FACE = key("warm", "bark1", "leaf0", "leaf3", "leaf5", "amber1", r="cloth5", T="siding7")
p.rows(20, 26, FACE, "..BBBBB.", "BBB...BB")
p.rows(37, 26, FACE, ".BBBBB..", "BB...BBB")
# Eyes: bright, pushed up by the smile.
p.rows(18, 30, FACE, "...mmmmm..", "..KKKKKKK.", "KKWIPPIWWK", "..WIPPIWw.", "..mwiiwmm.", "...mmmm...")
p.rows(37, 30, FACE, "..mmmmm...", ".KKKKKKK..", "KWIPPIWWKK", ".WIPPIWw..", ".mwiiwmm..", "..mmmm....")
p.dots("linen4", (22, 32), (40, 32))
p.rows(29, 34, FACE, "..hm..", "..hm..", ".hhm..", ".hhbm.", "hhhbmm", "mbbbms", ".smss.")
# One soft flush, from the kitchen.
p.rows(18, 39, FACE, ".rrr", "rrrr")
p.rows(43, 39, FACE, "rrr.", "rrrr")
# Mouth: open mid welcome, one band of light.
p.rows(24, 42, FACE, "d..............d", ".dddddddddddddd.", "..TTTTTTTTTTTT..", "...dTTTTTTTTd...", "....dddddddd....", "......FFFF......")
p.save("hattie")

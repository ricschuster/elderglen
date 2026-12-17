"""V6q4 (note 136, V6): the hand placed marks round on the restored hall key frame (T plan, 896x592).

Run once (the JSON is the source afterwards). Writes `marks-v6q4.json`: explicit pixels [x, y, op] in key
frame pixels, applied by `keyframe_hall.py` to the stone shell, the floors and the chimney breast:
chips and cracks on the flags, scuffs at every room passage and in front of the hearths, a worn path
along the runner from the door to the table and from the great hall to each end room, wear under the
benches and at the table ends, soot above every lamp and both hearths. Ops as in V6n4: u one step lighter,
d one step darker, k a crack (stone 1), s soot (two steps darker, on stone and walls).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6n4 as n4  # noqa: E402

BM = n4.BM


def line(x0, y0, x1, y1, gap, seq="wqwpws"):
    """Dabs of worn path along a line, bitmaps cycling, offset by hand-like jitter."""
    n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) / gap))
    out = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i // n + (i * 3 % 5) - 2
        y = y0 + (y1 - y0) * i // n + (i * 7 % 5) - 2
        out.append((seq[i % len(seq)], x, y, "u"))
    return out


PATH = []
PATH += line(404, 522, 404, 262, 13) + line(455, 514, 455, 262, 13)  # the door to the great hall, along the runner
PATH += line(412, 250, 412, 232, 9, "wp") + line(442, 252, 440, 232, 9, "wq")  # runner mouth to the table
PATH += line(400, 236, 200, 240, 15) + line(200, 240, 168, 214, 11) + line(166, 204, 132, 196, 9, "qwp")  # Hearth
PATH += line(470, 236, 660, 240, 15) + line(660, 240, 704, 214, 11) + line(708, 204, 744, 196, 9, "qwp")  # Last Seat
PATH += line(396, 372, 396, 392, 9, "w") + line(392, 396, 312, 396, 12) + line(306, 392, 250, 396, 12)  # Foragers
PATH += line(468, 372, 468, 392, 9, "w") + line(472, 396, 570, 396, 12) + line(576, 392, 610, 396, 12)  # Larder
PATH += line(416, 108, 416, 94, 7, "wq") + line(446, 108, 446, 94, 7, "wp")  # hearth bay to the hall
SCUFF_AT = [  # passages (hall side and room side), the hearth fronts, the hub, the entry hall
    ("p", 134, 180), ("q", 140, 202), ("s", 148, 190), ("t", 152, 212), ("s", 130, 214),
    ("p", 724, 180), ("q", 730, 202), ("s", 738, 190), ("t", 722, 212), ("s", 744, 214),
    ("p", 308, 386), ("q", 318, 404), ("s", 328, 392), ("t", 340, 402), ("s", 296, 400),
    ("p", 484, 386), ("q", 500, 404), ("s", 514, 392), ("t", 526, 402), ("s", 560, 398),
    ("q", 410, 82), ("p", 424, 90), ("s", 440, 84), ("t", 448, 92), ("s", 418, 98),  # in front of the bay hearth
    ("p", 84, 134), ("q", 96, 138), ("s", 110, 132), ("t", 120, 142), ("s", 90, 146),  # in front of the wide hearth
    ("q", 372, 300), ("p", 392, 312), ("t", 470, 304), ("s", 488, 318), ("p", 380, 330), ("q", 482, 340),
    ("s", 396, 440), ("t", 408, 470), ("p", 452, 460), ("q", 440, 500), ("s", 406, 510), ("t", 458, 492),
    ("p", 290, 150), ("q", 312, 120), ("s", 540, 122), ("t", 600, 118),  # the stall and the east wall bench
]
BENCH_WEAR = []  # wear under the benches, at the table ends
for xx in range(236, 620, 38):
    BENCH_WEAR.append(("s" if xx % 2 == 0 else "t", xx, 228 + (xx // 38) % 3))
    BENCH_WEAR.append(("t" if xx % 2 == 0 else "s", xx + 14, 153 - (xx // 38) % 2))
BENCH_WEAR += [("p", 198, 168), ("q", 204, 192), ("s", 208, 210), ("t", 196, 182), ("p", 644, 170), ("q", 650, 194),
               ("s", 646, 210), ("t", 654, 182), ("p", 350, 236), ("p", 500, 236), ("q", 420, 244)]
CHIPS = [(x, y) for x, y in (
    (170, 120), (182, 270), (196, 140), (212, 118), (236, 262), (248, 130), (264, 276), (284, 244), (300, 264),
    (318, 130), (336, 252), (352, 118), (366, 276), (380, 268), (398, 132), (404, 118), (466, 120), (480, 244),
    (498, 140), (512, 268), (524, 118), (548, 262), (562, 130), (580, 276), (596, 244), (618, 128), (642, 262),
    (660, 120), (676, 276), (692, 140), (706, 252), (172, 394), (188, 440), (206, 352), (226, 458), (240, 372),
    (262, 346), (282, 436), (296, 462), (366, 330), (378, 348), (388, 458), (396, 520), (410, 340), (474, 352),
    (490, 440), (502, 516), (350, 480), (356, 506), (508, 478), (562, 358), (588, 446), (610, 360), (626, 430),
    (688, 350), (64, 160), (118, 208), (72, 236), (146, 156), (758, 168), (800, 220), (840, 150))]
CRACKS = [(x, y) for x, y in (
    (192, 132), (232, 268), (306, 120), (342, 262), (386, 128), (470, 268), (494, 124), (534, 262), (604, 126),
    (664, 268), (702, 132), (218, 376), (250, 430), (290, 354), (372, 346), (392, 478), (494, 350), (508, 494),
    (580, 372), (622, 444), (152, 232), (692, 234), (396, 502), (240, 138))]
LAMPS = [(42, 94), (812, 94), (184, 318), (600, 318), (352, 78), (496, 78), (128, 158), (704, 158),
         (312, 304), (536, 304)]  # lamp sprite tops (x, y): see LAMPS in keyframe_hall.py
HEARTH_SOOT = [(86, 70), (96, 66), (106, 72), (116, 68), (122, 74), (424, 12), (432, 8), (440, 14), (428, 18),
               (436, 20)]  # above the wide hearth's hood and the bay hearth's hood


def marks():
    out = []
    for name, x0, y0, op in PATH:
        for dy, row in enumerate(BM[name]):
            for dx, c in enumerate(row):
                if c == "x":
                    out.append([x0 + dx, y0 + dy, op])
    for name, x0, y0 in SCUFF_AT + BENCH_WEAR:
        for dy, row in enumerate(BM[name]):
            for dx, c in enumerate(row):
                if c == "x":
                    out.append([x0 + dx, y0 + dy, "u"])
    for x0, y0 in CHIPS:
        for dy, row in enumerate(BM["c"]):
            for dx, c in enumerate(row):
                if c == "x":
                    out.append([x0 + dx, y0 + dy, "d"])
    for x0, y0 in CRACKS:
        for dy, row in enumerate(BM["k"]):
            for dx, c in enumerate(row):
                if c == "x":
                    out.append([x0 + dx, y0 + dy, "k"])
    for lx, ly in LAMPS:  # a streak above the lantern: 7 tall, tapering
        for k, (dx0, dx1) in enumerate(((0, 2), (0, 2), (0, 1), (0, 1), (1, 1), (0, 0), (0, 0))):
            for x in range(lx + 7 + dx0, lx + 7 + dx1 + 1):
                out.append([x, ly + 8 - k * 2, "s"])
    for x, y in HEARTH_SOOT:
        for k in range(4):
            out.append([x + k % 2, y - k, "s"])
    return out


if __name__ == "__main__":
    m = marks()
    with open(os.path.join(HERE, "marks-v6q4.json"), "w") as fh:
        json.dump(m, fh)
    print("V6q4 marks:", len(m))

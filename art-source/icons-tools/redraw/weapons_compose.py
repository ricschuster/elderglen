def compose_switch(hazel=False):
    inner = {}
    for y in range(1, 13):
        lx, dx = 13 - y, 14 - y
        if y <= 4 and not hazel:
            inner[(lx, y)] = ("m", "S" if y <= 2 else "L"); inner[(dx, y)] = ("m", "D")
        elif y <= 8:
            inner[(lx, y)] = ("w", "h" if (hazel and y in (3, 6)) else "l"); inner[(dx, y)] = ("w", "d")
        else:
            dark = y % 2 == 0
            inner[(lx, y)] = ("w", "p" if dark else "r"); inner[(dx, y)] = ("w", "p" if dark else "P")
            inner[(dx + 1, y)] = ("w", "q" if dark else "p")
    if not hazel:
        for p in [(3, 7), (4, 8), (5, 9), (6, 10)]: inner[p] = ("m", "L")
        inner[(3, 7)] = ("m", "S")
        for p in [(4, 7), (5, 8), (6, 9), (7, 10)]: inner[p] = ("m", "D")
        inner[(4, 7)] = ("m", "M")
    k = "m" if not hazel else "w"
    knob = {(0, 13): "R", (1, 13): "G", (0, 14): "G", (1, 14): "g", (2, 13): "M", (2, 14): "D", (1, 15): "D", (0, 15): "M"} if not hazel else {(0, 13): "h", (1, 13): "l", (0, 14): "l", (1, 14): "d", (2, 13): "d", (2, 14): "k", (0, 15): "d", (1, 15): "k"}
    for p, r in knob.items(): inner[p] = (k, r)
    g = [["."] * 16 for _ in range(16)]
    for (x, y), (m, r) in inner.items(): g[y][x] = r
    for (x, y), (m, r) in inner.items():
        for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ddx, y + ddy
            if 0 <= X < 16 and 0 <= Y < 16 and (X, Y) not in inner:
                if g[Y][X] == "." or m == "m": g[Y][X] = "O" if m == "m" else "o"
    return ["".join(r) for r in g]

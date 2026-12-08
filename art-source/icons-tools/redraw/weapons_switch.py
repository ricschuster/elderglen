def gen_switch(hazel=False, TIP=3, TOP=14):
    def part(x, y):
        if not (0 <= x < 16 and 0 <= y < 16): return None
        u, v = x - y, x + y
        if -7 <= u <= -4 and 9 <= v <= 18 and not hazel: return "g"
        if -7 <= u <= -4 and 11 <= v <= 16 and hazel: return "g"
        if -16 <= u <= -14 and 11 <= v <= 16: return "n"
        if -13 <= u <= -8 and 11 <= v <= 16: return "w"
        if -3 <= u <= TOP and 12 <= v <= 15:
            if u >= TOP - 1 and v != 13 and v != 14: return None
            return "t" if u >= TIP else "s"
        return None
    rows = []
    for y in range(16):
        row = ""
        for x in range(16):
            p = part(x, y); u, v = x - y, x + y
            if p is None: row += "."; continue
            edge = any(part(x + dx, y + dy) is None for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)))
            if p == "s" or (p == "t" and hazel):
                row += "o" if edge else ("h" if v == 13 and u % 4 == 0 else "l" if v == 13 else "d")
            elif p == "t":
                row += "O" if edge else ("S" if v == 13 and u >= TOP - 4 else "L" if v == 13 else "D")
            elif p == "n":
                if hazel: row += "o" if edge else ("l" if v <= 13 else "d"); continue
                row += "O" if edge else ("S" if v <= 12 else "L" if v <= 13 else "D")
            elif p == "g":
                if hazel: row += "o" if edge else ("l" if u == -6 else "k"); continue
                row += "O" if edge else ("S" if v <= 11 and u == -6 else "L" if u == -6 else "D")
            else:  # wrapped grip
                if edge: row += "o"; continue
                dark = (u % 2 == 0)
                c = "r" if v <= 13 else "p"
                if dark: c = "p" if v <= 13 else "q"
                row += c
        rows.append(row)
    return rows

def gen_pin():
    U0, U1, V0, V1, HV0, HV1, HU = -8, 6, 11, 19, 13, 16, 14
    def part(x, y):
        if not (0 <= x < 16 and 0 <= y < 16): return None
        u, v = x - y, x + y
        if U0 <= u <= U1 and V0 <= v <= V1: return "b"
        if abs(u) <= HU and HV0 <= v <= HV1 and (u > U1 or u < U0): return "h"
        return None
    BODY = {12: "S", 13: "L", 14: "L", 15: "M", 16: "M", 17: "D", 18: "D"}
    UP = {"S": "S", "L": "S", "M": "L", "D": "M"}
    DN = {"S": "L", "L": "M", "M": "D", "D": "O"}
    rows = []
    for y in range(16):
        row = ""
        for x in range(16):
            p = part(x, y); u, v = x - y, x + y
            if p is None: row += "."; continue
            edge = any(part(x + dx, y + dy) is None for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)))
            if p == "b":
                if edge: row += "O"; continue
                c = BODY.get(v, "D")
                if u in (U1 - 1, U0 + 1): c = UP[c]
                elif u in (U1 - 2, U0 + 2): c = DN[c]
                row += c
            else:
                if edge: row += "o"; continue
                row += "l" if v == HV0 + 1 else "d"
        rows.append(row)
    return rows
if __name__ == "__main__":
    for r in gen_switch(): print(r)
    print()
    for r in gen_switch(True): print(r)

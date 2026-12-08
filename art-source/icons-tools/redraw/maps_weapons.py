exec(open(S + "/weapons_switch.py").read().split('if __name__')[0])
MAPS = {}
MAPS["sling"] = [
".OOO........OOO.",
"OSDOe......eOLDO",
"OLDO.e....e.OLDO",
".OLDO.eqqe.OLDO.",
".OLDO.qrPq.OLDO.",
"..OLDOqPpqOLDO..",
"..OLDO.qq.OLDO..",
"...OLDO..OLDO...",
"...OLMDOOLMDO...",
"....OLMRGMDO....",
".....OLGgDO.....",
".....ohlldo.....",
".....okkkko.....",
".....ohlldo.....",
".....okkkko.....",
"......oooo......",
]
MAPS["pin"] = gen_pin()
exec(open(S + "/weapons_compose.py").read())
MAPS["switch"] = compose_switch()
MAPS["hazel"] = compose_switch(True)
def over(m, x, y, rows):
    m = [list(r) for r in m]
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch not in " .": m[y + j][x + i] = ch
    return ["".join(r) for r in m]
MAPS["hazel"] = over(MAPS["hazel"], 9, 6, ["FF..", "FjF.", ".FjF", "..Ff", "...f"])
MAPS["pin"] = over(MAPS["pin"], 6, 7, ["RG", "Gg"])

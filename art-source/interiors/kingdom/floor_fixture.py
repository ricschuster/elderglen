"""V6k1: the kingdom floor lookup as the Outpost key frame makes it, for the game's test.

    python3 art-source/interiors/kingdom/floor_fixture.py

Writes `tests/fixtures/kingdom-floor.json`: for the 36 by 30 cells from the origin, the flag ninth
(`<block><i>`) `keyframe_outpost.shell.floor_at` picks, row by row (the running bond and `pick`).
"""
import json
import os

import keyframe_outpost as ko

W, H = 36, 30
ROOT = ko.ROOT


def ninth(x, y):
    by = y // 3
    x = x + by % 3
    return "abcd"[ko.pick(x // 3, by)] + str((y % 3) * 3 + x % 3)


rows = [" ".join(ninth(x, y) for x in range(W)) for y in range(H)]
with open(os.path.join(ROOT, "tests", "fixtures", "kingdom-floor.json"), "w") as f:
    json.dump({"width": W, "height": H, "rows": rows}, f, indent=2)
    f.write("\n")
print("wrote tests/fixtures/kingdom-floor.json")

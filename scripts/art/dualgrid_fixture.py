#!/usr/bin/env python3
"""dualgrid_fixture: the pieces `px dualgrid` places on the terrain preview map, per ground,
written to tests/fixtures/dualgrid-preview.json so the game's picker (src/core/dualgrid.ts)
is tested against px on the same map (note 116: one rules table, tested both sides).
Rerun after a change to the rules or to px's choice:
python3 scripts/art/dualgrid_fixture.py && npx prettier --write tests/fixtures/dualgrid-preview.json
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

GROUNDS = [("grass", "terrain/grass-spring.png"), ("path", "terrain/path-spring.png")]


def main():
    rules = px.load_rules()
    rows = px.read_map(os.path.join(ROOT, "art-source", "terrain", "preview-map.txt"))
    h, w = len(rows), len(rows[0])
    letters = rules["letters"]
    out = {"rows": rows, "grounds": {}}
    for ground, src in GROUNDS:
        _, _, names = px.read_sheet(os.path.join(ROOT, "art-source", src))
        cells = set(names)

        def has(cx, cy, g=ground):
            cx, cy = min(w - 1, max(0, cx)), min(h - 1, max(0, cy))
            return g in letters.get(rows[cy][cx], [])
        suf = rules["diagonal"]["strip"]["suffix"]
        placed = []
        for y in range(h + 1):
            for x in range(w + 1):
                got = px.choose_piece(has, x, y, rules)
                if got is None:
                    continue
                ns = [px.pick_variant(cells, n, x, y, ground, rules) or (
                      n.endswith(suf) and
                      px.pick_variant(cells, n[:-len(suf)], x, y, ground, rules)) or None
                      for n in px.strip_names(got[0], has, x, y, ground, rules)]
                if None in ns and got[0] != (got[1],):
                    ns = [px.pick_variant(cells, got[1], x, y, ground, rules)]
                if None in ns:
                    continue
                placed += [[n, x, y] for n in ns]
        out["grounds"][ground] = {"cells": names, "placed": placed}
    path = os.path.join(ROOT, "tests", "fixtures", "dualgrid-preview.json")
    with open(path, "w") as f:
        json.dump(out, f, separators=(",", ":"))
        f.write("\n")
    print(f"wrote {os.path.relpath(path, ROOT)}")


if __name__ == "__main__":
    main()

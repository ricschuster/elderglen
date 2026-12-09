# Mine rock nodes redraw scripts (note 115, IR14): FROZEN

- `draw_rocks.py`: the 11 mine rock nodes of `art/nature/nature-rocks.png` redrawn by the icon
  drawing rules as world objects (IR14a, 2026-12-08), reshaped in the shape pass (IR14a2,
  2026-12-08). Three hand map bodies in the farm's `stone` ramp (`ROUND`, `WIDE`, `TALL`:
  asymmetric lumps with a big lit top left face and a notch or ledge), each node keeping one; the
  ores are set into the faces with `ore()` (nuggets), `blotch()` (iron), `chunk()` (coal),
  `fleck()` (Hearthsilver) and `crystal()` (gem). Hard rock (`shoal`), the geode (`timber` crust,
  jagged crack) and quartz (`point()`) have their own shapes.
- **FROZEN** since IR14a2: the 11 PNGs (`art-source/nature-rocks/<key>.png`) and their cells in
  `nature-rocks.png` are the source, edited with px; `--write` refuses. The script stays as the
  record of how they were built.
- `review_ir14.py`: the 11 before (git `HEAD`, or `--ref=<commit>`) and after at 3x on a dark cave
  floor, a row after on the farm green beside a farm stone and boulder, then the 11 at 1x, into
  `art-source/build/review/ir14a-rocks-3x.png` (or `--out=<name.png>`).
- `nature-rocks.json` is never changed.
- `rock-coal.png` was hand edited in IR14a3 (2026-12-08): the PNG now differs from what
  `draw_rocks.py` draws; the PNG is the source.

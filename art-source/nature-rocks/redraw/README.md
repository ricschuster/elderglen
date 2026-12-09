# Mine rock nodes redraw scripts (note 115, IR14)

- `draw_rocks.py`: the 11 mine rock nodes of `art/nature/nature-rocks.png` redrawn by the icon
  drawing rules as world objects (IR14a, 2026-12-08). One shared rock body in the farm's `stone`
  ramp (a lit top face over a front face, outlined in `stone` 0), in three variants (`ROUND`,
  `WIDE`, `TALL`), each node keeping one; the ores are set into the faces with `ore()` (nuggets
  and veins), `fleck()` (Hearthsilver, `azure`) and `crystal()` (gem and quartz points). Hard rock,
  the geode and quartz have their own shapes. With `--write` it writes
  `art-source/nature-rocks/<key>.png` and pastes the 11 cells into `nature-rocks.png` in place.
- `review_ir14.py`: the 11 before (git `HEAD`, or `--ref=<commit>`) and after at 3x on a dark cave
  floor, a row after on the farm green beside a farm stone and boulder, then the 11 at 1x, into
  `art-source/build/review/ir14a-rocks-3x.png` (or `--out=<name.png>`).
- `nature-rocks.json` is never changed.
- A shape pass (IR14a2) follows. After it, set `FROZEN = True` in `draw_rocks.py`: the PNGs and
  their cells become the source, edited with px, and `--write` refuses.

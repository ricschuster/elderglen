# Placed machines redraw scripts (note 115, IR15)

- `draw_machines.py`: the 25 placed machines of `art/placed/placed-machines.png` redrawn by the
  icon drawing rules (IR15a, 2026-12-08). Each picture is both the world object (one tile, drawn
  from the tile's bottom centre) and the backpack icon: a solid object seen a little from above,
  lit from the top left, outlined in its own material's darkest step, standing on the bottom row.
  Built on the IR5 shape kit through the misc redraw (`shapes`, `box`, `lines_on`, `P`, `R`,
  `poly`, `ell`). `machine-ready` is the done mark drawn over a machine on the same tile (top 6
  rows only); the tappers are small and mid cell, as the tree is drawn under them.
- `--write` writes `art-source/placed-machines/<name>.png` and pastes the 25 cells into
  `placed-machines.png` in place (index 0 transparent). Set `FROZEN = True` after the shape pass
  (IR15a2); from then the PNGs are the source, edited with px, and `--write` refuses.
- `review_ir15.py`: the 25 before (git `HEAD`, or `--ref=<commit>`) and after at 3x on the farm
  green, a row after on a shed floor brown, three machines with `machine-ready` over them, the
  tappers over a trunk strip and the shellfish pots on water, then the 25 at 1x, into
  `art-source/build/review/ir15a-machines-3x.png` (or `--out=<name.png>`).
- `placed-machines.json` is never changed.

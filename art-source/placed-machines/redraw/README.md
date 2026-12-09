# Placed machines redraw scripts (note 115, IR15)

- `draw_machines.py`: the 25 placed machines of `art/placed/placed-machines.png` redrawn by the
  icon drawing rules (IR15a, 2026-12-08). Each picture is both the world object (one tile, drawn
  from the tile's bottom centre) and the backpack icon: a solid object seen a little from above,
  lit from the top left, outlined in its own material's darkest step, standing on the bottom row.
  Built on the IR5 shape kit through the misc redraw (`shapes`, `box`, `lines_on`, `P`, `R`,
  `poly`, `ell`). `machine-ready` is the done mark drawn over a machine on the same tile (top 6
  rows only); the tappers are small and mid cell, as the tree is drawn under them.
- `--write` wrote `art-source/placed-machines/<name>.png` and pasted the 25 cells into
  `placed-machines.png` in place (index 0 transparent). FROZEN since the shape pass (IR15a2,
  2026-12-08): `FROZEN = True`, the 25 PNGs and their sheet cells are the source, edited with px,
  and `--write` refuses. The script stays as the record of how they were drawn.
- `hand_ir15a2.py`: the IR15a2 hand pass, kept as a record: named (ramp, step) values set at
  named pixels of six PNGs, then all 25 cells pasted into `placed-machines.png`. Already applied.
- `hand_ir15a3.py`: the IR15a3 hand fix, kept as a record: the bee house and the oil maker
  cleared and redrawn whole as named (ramp, step) values at named pixels, all 25 cells pasted, and
  a review rendered to `art-source/build/review/ir15a3-machines.png`. Already applied.
- `hand_ir15a4.py`: the IR15a4 style match, kept as a record: reads the 25 PNGs at the IR15a3
  commit, moves them onto the icons' clean ramps (wood and frames `hair`, iron brighter `silver`,
  brick `fruit`, wicker `hair`), rounds hard box corners, adds a rim light, then hand edits (one
  cream shine each; the keg, charcoal kiln, oil maker and dehydrator redrawn whole), pastes all 25
  and renders `art-source/build/review/ir15a4-machines-3x.png`. Already applied.
- `review_ir15.py`: the 25 before (git `HEAD`, or `--ref=<commit>`) and after at 3x on the farm
  green, a row after on a shed floor brown, three machines with `machine-ready` over them, the
  tappers over a trunk strip and the shellfish pots on water, then the 25 at 1x, into
  `art-source/build/review/ir15a-machines-3x.png` (or `--out=<name.png>`; the IR15a2 review is
  `--out=ir15a2-machines-3x.png`).
- `placed-machines.json` is never changed.

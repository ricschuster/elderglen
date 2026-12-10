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

## Since IR15b1: the record for the 8 small cells only

IR15b1 (2026-12-08) moved the 17 machines to `art/placed/placed-machines-tall.png` (cell 16 by
32) and repacked `placed-machines.png` to 8 cells (garden pot, `machine-ready`, shellfish pots,
sprinklers, tappers). `draw_machines.py` and the `hand_ir15a*.py` scripts above are now the
record for those 8 small cells only: none of them can write any more (`draw_machines.paste` and
each hand script's main exit), as the old 25 cell layout would break both sheets.
`review_ir15.py` only reads, but expects the old 25 cell sheet.

## Person-height machines (IR15b2)

- `draw_machines_tall.py`: the 17 machines redrawn at 16 wide by 32 tall (IR15b2, 2026-12-08),
  grown from the 16x16 designs, with a small kit (`block`, `cyl`, `spans`, then `finish` for the
  rounded corners, the outline in each part's darkest step and the rim light). `--write` wrote
  `art-source/placed-machines/tall/<name>.png` and pasted the 17 cells into
  `placed-machines-tall.png` (index 0 transparent). FROZEN since the IR15b2 hand pass:
  `FROZEN = True`, the 17 PNGs in `tall/` and their sheet cells are the source, edited with px,
  and `--write` refuses.
- `hand_ir15b2.py`: the IR15b2 hand pass, kept as a record: named (ramp, step) values at named
  pixels on a fresh draw, then all 17 cells pasted. Already applied; refuses while FROZEN.
- `hand_ir15b3.py`: the IR15b3 hand fix, kept as a record: edits the bee house and oil maker
  PNGs in `tall/` in place (the bee roof a wide, low gable with a fascia board; the oil maker's
  millstone a flat stone wheel round a wooden axle stub), pastes all 17 and renders
  `art-source/build/review/ir15b3-machines.png`. Already applied.
- `review_ir15b.py`: the 17 before (git `HEAD`, or `--ref=<commit>`) and after at 3x on grass,
  the after row on a shed floor, five machines beside the player and three with `machine-ready`
  lifted 16 px, then the 17 at 1x and 2x beside the tool icons, into
  `art-source/build/review/ir15b2-machines-3x.png` (or `--out=<name.png>`).
- `placed-machines-tall.json` is never changed.

## The style key (IR15c1)

- `hand_keg_c1.py`: the keg drawn truly by hand at 16 by 32 (one character per pixel, a legend
  of home palette values, no kit), the style key the other tall machines follow (note 115,
  IR15c1). Writes `tall/machine-keg.png` and pastes only the keg cell; `--review` renders
  `art-source/build/review/ir15c1-keg.png`. Edit the grid and rerun.
- `hand_keg_c2.py`: the keg redrawn by hand, lying on its side on a plank stand, in lighter
  honey wood with calm shading (note 115, IR15c2); supersedes `hand_keg_c1.py`, kept as the
  record (rerunning c1 would overwrite the keg). `--review` renders
  `art-source/build/review/ir15c2-keg.png`.
- `hand_keg_c3.py`: the IR15c3 refining pass on the c2 keg (note 115): a continuous iron hoop
  round the end disc, a smooth lighter face, a clean spout and drip, a rounder dome and a
  stand with a cross board. The current keg; c1 and c2 are the record (rerunning either would
  overwrite it). `--review` renders `art-source/build/review/ir15c3-keg.png`.
- `hand_keg_c4.py`: the IR15c4 keg after an independent review (note 115): the end inset with
  the side staves beside it, a flat end with a chime shadow, cool two-colour hoops, an iron tap
  through the end's bottom edge, a cradle with two open legs, the `amber` ramp only and a
  `timber` 0 outline. The current keg; c1 to c3 are the record (rerunning any would overwrite
  it). `--review` renders `art-source/build/review/ir15c4-keg.png` (c4, c3, c2 at 8x).
- `hand_keg_c5.py`: the IR15c5 palette pass on the c4 keg (note 115): neutral `stone` iron,
  one hoop, honey wood on `hair` 5 with two `amber` 4 highlights, a rounder dome, curved legs.
  The current keg; c1 to c4 are the record (rerunning any would overwrite it). `--review`
  renders `art-source/build/review/ir15c5-keg.png` (c5, c4, c3 at 8x).
- `hand_keg_c6.py`: the IR15c6 form pass on the c5 keg (note 115): a domed top, a second thin
  hoop, stave seams leaning inward, a slight bulge. The current keg; c1 to c5 are the record
  (rerunning any would overwrite it). `--review` renders
  `art-source/build/review/ir15c6-keg.png` (c6, c5, c4 at 8x).
- `hand_keg_c7.py`: the locked keg (IR15c7, note 115), the style key for the other tall
  machines: c6 with the middle hoop's light row and shade-step upper seams. The current keg; c1
  to c6 are the record (rerunning any would overwrite it). `--review` renders
  `art-source/build/review/ir15c7-keg.png` (c7, c6, c4 at 8x).
- `hand_ir16b3.py`: tall machines batch 3 by hand (IR16b3, note 115), the mining machines; `--review` renders `art-source/build/review/ir16b3-batch3.png`.
- `hand_ir16b4.py`: tall machines batch 4 by hand (IR16b4, note 115), the farm crafts; `--review` renders `art-source/build/review/ir16b4-batch4.png`.

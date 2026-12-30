# Misc sheet redraw scripts (note 115, IR11)

- `draw_misc.py`: the 23 icons of `art/items/items-misc.png` redrawn by the icon drawing rules on
  the IR5 shape kit (`art-source/icons-fish-goods/redraw/draw_goods.py`), the IR4 fish kit
  (`art-source/icons-fish/redraw/fishkit.py`, for the two pier fish frostveil and hush lantern)
  and one hand role map (the old boot). Helpers: `box()` (a block seen a little from above: a lit
  top face, a front face and a shaded right side face, flat steps of one ramp, used by the battery
  pack, coop heater, letter and totem), `grid()` (a hand role map) and `lines_on()` (thin lines
  over a drawn icon). With `--write` it writes `art-source/icons-misc/icon-<key>.png` and pastes
  the 23 cells into `art/items/items-misc.png` in place.
- `review_ir11.py`: every cell of the sheet before (the IR10b commit `86573ea0`, or `--ref=<commit>`) and after at
  3x on the slot colour, then all 23 at 1x, into `art-source/build/review/ir11-misc-3x.png` (or
  `--out=<name.png>`).
- `items-misc.json` is never changed.
- FROZEN since the shape pass (IR11b, 2026-12-08): the 23 `icon-<key>.png` and their cells in
  `items-misc.png` are the source, edited with px; `draw_misc.py --write` refuses. The script stays
  as the record of how they were built, the IR11b redraws included. The IR11b review is
  `review_ir11.py --ref=7117991e --out=ir11b-misc-3x.png` (before at the IR11 art commit).
- `draw_charms.py` (note 156): the three charm icons (Beach, Mountain, Home: a pendant on a loop
  of cord). Their PNGs are the source, edited with px; the script only pastes them into their
  cells of the sheet. The Beach charm's post in `draw_misc.py` is history.

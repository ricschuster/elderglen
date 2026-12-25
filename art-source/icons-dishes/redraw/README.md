# Dish icon redraw scripts (note 115, IR8)

- `draw_dishes.py`: the build of all 30 dish icons on the IR5 shape kit
  (`art-source/icons-fish-goods/redraw/draw_goods.py`) plus a few hand touches. Shared forms: one
  deep `azure` bowl for the five soups and stews (each told by one bold detail out of the broth),
  one `cream` plate with a lit rim for the seven plated dishes, the food piled high on it. It
  writes `art-source/icons-dishes/icon-<key>.png` only with `--write`.
- `review_ir8.py`: before (origin/main, or `--ref=<commit>`) and after at 3x, then all 30 at 1x
  and 2x, into `art-source/build/review/ir8-dishes-3x.png`.
- `draw_suppers.py`: the first 16 heart suppers (note 146 G4), on the same kit plus hand-placed maps,
  each with its own vessel or outline. Always writes `pc-G04-dishes-sheet.png` for review; icons only
  with `--write`.
- `draw_suppers2.py`: the last 15 dishes (note 146 G4), hand-placed maps, and the two goods still
  without a picture: the garden pot (`icons-materials/`) and the refined crystal (`icons-minerals/`).
  Always writes `pc-G04-dishes2-sheet.png` for review; icons only with `--write`.
- The old `dishes-seed.py` is frozen; never run it.
- Repack only these cells with `dishes_icons()` in `scripts/art/export_glimpse.py` (import it and
  call only that function); restore any formatting-only change to `items-dishes.json`.

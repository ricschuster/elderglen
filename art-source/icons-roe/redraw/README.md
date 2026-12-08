# Roe and aged roe icon redraw script (note 115, IR6)

- `draw_roe.py`: draws the two base forms by the icon drawing rules (roe, IR6b: seven big eggs
  mounded in a shallow wooden dish, each with a lit rim, a cream shine dot and a dark eye spot; aged roe: a tall sealed jar
  with a wooden lid, a warm cream label band and the eggs seen through the glass, a step darker) with
  the shape kit of `art-source/icons-fish-goods/redraw/draw_goods.py`. With `--write` it writes
  `base-roe.png`, `base-aged-roe.png` and re-tints all 124 `icon-roe-<fish>.png` and
  `icon-aged-roe-<fish>.png`; it always renders `art-source/build/review/ir6b-roe-3x.png`
  (bases before and after, twelve tinted samples at 1x and 2x, crop icons at 1x for size).
- Tint contract: only the `silver` ramp of a base is egg colour; `tint` and `TINT` are imported
  from `../roe-seed.py` (loaded as a module, its frozen `main` never runs), so a new fish gets
  its roe by adding a `TINT` row there. Dish, glass, jar outline, lid, label and the shine dots
  stay as drawn.
- The old `roe-seed.py` stays frozen (its `main` exits at once); never run it.
- Repack only these cells with `roe_icons()` in `scripts/art/export_glimpse.py` (import it and
  call only that function); restore any formatting-only change to `items-fish.json`.

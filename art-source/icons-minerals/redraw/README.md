# Mineral icon redraw scripts (note 115, IR9)

- `mineralkit.py`: the kit, on the IR5 shape kit (`art-source/icons-fish-goods/redraw/draw_goods.py`).
  Faceted pieces (flat or lit facets, one outline per piece, seams against pieces behind),
  `prism` (a crystal point with three faces and a bevelled, flat or double tip), `box` (an
  ingot or rhomb from three faces), `nugget`, `sparkle`, `diag_prism` (a pixel exact 45 degree
  point, kept for IR9b), `write`.
- `draw_minerals.py`: the 34 icons of IR9a (ores, bars, geodes, plain stones, shards and
  crystals). It writes `art-source/icons-minerals/icon-<key>.png` only with `--write`; `--only=a,b`
  builds a few. It imports `GEMS` from `draw_gems.py`, so one run builds all 69.
- `draw_gems.py`: the 35 icons of IR9b: `gem` (a cut gem from any girdle outline: brilliant
  sectors or step rings, a framed table, a pavilion band, a glint), `dome` (cabochons, opals),
  `pebble` (tumbled stones), `slab` (a banded slice over its edge face), the winter pearl.
- `review_ir9.py`: before (origin/main, or `--ref=<commit>`) and after at 3x, then all 69 icons
  of the sheet at 1x and 2x, into `art-source/build/review/ir9a-minerals-3x.png` (`--out=` to rename;
  `--gems` keeps the before and after rows to the IR9b half).
- The old `minerals-seed.py` is frozen; never run it.
- Repack only these cells with `minerals_icons()` in `scripts/art/export_glimpse.py` (import it and
  call only that function); restore any formatting-only change to `items-minerals.json`.

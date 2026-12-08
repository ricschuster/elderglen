# Artisan icon redraw scripts (note 115, IR7)

- `draw_artisan.py`: the build of all 43 artisan icons. The round bodies (mead jug, oil cruet)
  use the IR5 shape kit (`art-source/icons-fish-goods/redraw/draw_goods.py`); the cheese wheel is
  drawn from its geometry; since IR7b the dried goods share one
  form, a small heap of three or four big dried pieces (rings or halves, melon wedges, a mound of
  berries or rose hips, fanned pepper pods, whole mushroom caps with one gill side up), drawn on
  the shape kit per kind and coloured from `DRIED`; the dyes share one inkwell map coloured from `DYES`. It writes
  `art-source/icons-artisan/icon-<key>.png` only with `--write`.
- `maps_artisan.py`: hand-placed role maps for the goods and green tea (beer, wine, juice, honey,
  jam, mayonnaise, pickles, cloth, tea).
- `review_ir7.py`: before (origin/main) and after at 3x, then all 43 at 1x and 2x, into
  `art-source/build/review/ir7-artisan-3x.png`; with `--dried` only the dried goods, before at the
  IR7 draft commit, into `art-source/build/review/ir7b-dried-3x.png`.
- The old `artisan-seed.py` is frozen; never run it.
- Repack only these cells with `artisan_icons()` in `scripts/art/export_glimpse.py` (import it and
  call only that function); restore any formatting-only change to `items-artisan.json`.

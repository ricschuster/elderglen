# Fish goods and shellfish icon redraw scripts (note 115, IR5)

- `draw_goods.py`: a small shape kit and the build. A shape spec lists parts back to front
  (ellipses, tubes along a polyline, polygons), each lit from the top left in four bands of its
  own ramp and outlined in its darkest step, with a seam where it meets a part behind; options
  for growth rings, a spiral line, a band in another ramp and a cut (a pincer slit); then thin
  lines, pixel touches and glints. Fish specs go through `art-source/icons-fish/redraw/fishkit.py`.
  It writes `art-source/icons-fish-goods/icon-<key>.png` only with `--write` (`--only=a,b` for
  some) and always renders `art-source/build/review/ir5-fishgoods-new-3x.png`.
- `maps_goods.py`: the 18 specs. The five jellies share one moulded jelly (a lit top, two flutes,
  a shine down the left, light through it at the bottom right), told apart by hue and one mark.
  Frostfin, lamp minnow and midnight gar are fish kit specs. Imports `fishkit.py`, which brings
  in `art-source/icons-materials/redraw/iconmap.py` for the palette.
- `review_ir5.py`: before (origin/main, or a commit given) and after at 3x, then the after icons
  at 1x and 2x beside the forage shells, into `art-source/build/review/ir5-fishgoods-3x.png`.
- The old `fish-goods-seed.py` is frozen (it exits at once); never run it.
- Repack only these cells with `fish_goods_icons()` in `scripts/art/export_glimpse.py` (import it
  and call only that function); restore any formatting-only change to `items-fish.json`.

# Crop icon redraw scripts (note 115, IR2)

- `draw_crops.py`: the 27 crop harvest icons by the icon drawing rules; maps in
  `maps_crops.py`, helper `art-source/icons-materials/redraw/iconmap.py` (imported, not copied).
  Writes `art-source/crops/icon-<crop>.png` only with `--write`. The growth stages, `mini-*`
  and seed packets are not touched.
- Repack only `art/items/items-crops` with the icon half of `crop_art()` in
  `scripts/art/export_glimpse.py` (pack the `icon-*` list, then `write("items", "items-crops",
  ...)`), so the stage sheets stay as they are; restore the formatting-only change to
  `items-crops.json`.
- `review_ir2.py`: before (commit 62adf63b) and after review into
  `art-source/build/review/ir2-crops-3x.png`.

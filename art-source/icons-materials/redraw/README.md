# Materials icon redraw scripts (note 115, IR1)

- `draw_materials.py`: the 24 materials icons by the icon drawing rules; maps in
  `maps_materials.py`, helper `iconmap.py` (role letters, legend, build, 3x review). Writes the
  PNGs in `art-source/icons-materials/` only with `--write`; then re-export `items-materials`
  with `materials_icons()` in `scripts/art/export_glimpse.py` (restore its formatting-only JSON).
- `review_ir1.py`: before and after review of IR1 into `art-source/build/review/`.

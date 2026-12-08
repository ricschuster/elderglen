# Forage goods icon redraw script (note 115, IR1)

- `draw_forage.py`: the 7 forage goods icons by the icon drawing rules; maps in `maps_forage.py`,
  helper `art-source/icons-materials/redraw/iconmap.py`. Writes the PNGs in
  `art-source/icons-forage-goods/` only with `--write`; then re-export `items-forage` with
  `forage_goods_icons()` in `scripts/art/export_glimpse.py`.

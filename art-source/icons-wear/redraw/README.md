# Wear sheet redraw scripts (note 115, IR13)

- `draw_wear.py`: the 21 single icons of `art/items/items-wear.png` (14 rings, 6 boots, the ring
  box) redrawn by the icon drawing rules, on the misc redraw helpers
  (`art-source/icons-misc/redraw/draw_misc.py`, imported only, that script is frozen). The sheet
  is in name order, so the singles sit between the pair cells (cells 0, 14, 27, 39 to 41, 52, 62,
  63, 72, 80, 87, 93, 98, 102, 103, 106, 108 to 111); the script finds them by name.
- Rings share ONE band (`BAND`), a step map (0 outline, 1 shadow, 2 mid, 3 light, 4 shine)
  recoloured per ring with its metal ramp (`METALS`: gold, silver `silver`, iron `shoal`, copper
  `amber`, brass `post`). Each ring's identity is a 7 by 7 grid in `GEMS`, laid in the fixed
  setting box `BOX` at x 4 to 10, y 1 to 7; the band below is identical apart from metal.
- Forged pairs: `PAIR_BAND` (16 wide, a seam at x 7 and 8) carries two boxes of the same size,
  `PAIR_BOXES` A at x 1 to 7 and B at x 8 to 14 (y 1 to 7); x below 8 takes A's metal, the rest
  B's. `pair(a, b)` composes one cell; IR13b uses it for the 91 pair cells (not written here).
- Boots share one step map (`BOOT`, side view, toe right, the opening at the top) recoloured per
  boot, then one detail each; the ring box is a hand placed map.
- With `--write` it writes `art-source/icons-wear/icon-<name>.png` for the 21 singles, pastes only
  those cells into `items-wear.png`, and writes `pair-band.png` (the pair step map in greys, the two
  boxes as faint red frames) and `pair-preview.png` (4 sample pairs).
- `review_ir13.py`: the 21 cells before (git `HEAD`, or `--ref=<commit>`) and after at 3x on the
  slot colour, the 21 at 1x, then `pair-preview.png` at 3x, into
  `art-source/build/review/ir13a-wear-3x.png` (or `--out=<name.png>`).
- `items-wear.json`, `src/content/rings.json` and `src/content/boots.json` are never changed.

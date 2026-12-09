# Wear sheet redraw scripts (note 115, IR13)

**FROZEN since the shape pass (IR13a2, 2026-12-08):** the 21 `icon-<name>.png` files and their cells
in `art/items/items-wear.png` are the source, edited with `px`; `draw_wear.py --write` refuses. The
script stays as the record of how they were built and as the importable pair kit for IR13b. The hoop
fix (IR13a3) rewrote the 14 rings from the script by an outside call of `build()`, the guard kept.

- `draw_wear.py`: the 21 single icons of `art/items/items-wear.png` (14 rings, 6 boots, the ring
  box) redrawn by the icon drawing rules, on the misc redraw helpers
  (`art-source/icons-misc/redraw/draw_misc.py`, imported only, that script is frozen). The sheet
  is in name order, so the singles sit between the pair cells (cells 0, 14, 27, 39 to 41, 52, 62,
  63, 72, 80, 87, 93, 98, 102, 103, 106, 108 to 111); the script finds them by name.
- Rings share ONE band (`BAND`), a step map (0 outline, 1 shadow, 2 mid, 3 light, 4 shine)
  recoloured per ring with its metal ramp (`METALS`: gold, silver `silver`, iron `shoal`, copper
  `amber`, brass `post`). Since IR13a3 it is a round oval hoop, 13 wide (x 1 to 13) and 11 tall
  (y 5 to 15), with a 7 by 5 hole open to the slot colour. Each ring's identity is a 7 by 7 grid in
  `GEMS`, laid in the fixed setting box `BOX` at x 4 to 10, y 1 to 7, sitting on the hoop's top.
- Forged pairs: `PAIR_BAND` (the hoop widened by one column, x 1 to 14, a seam at x 7 and 8 on the
  near rim) carries two boxes of the same size, `PAIR_BOXES` A at x 1 to 7 and B at x 8 to 14
  (y 1 to 7); x below 8 takes A's metal, the rest B's. `pair(a, b)` composes one cell.
- How IR13b reads them: `import draw_wear` (the script refuses only `--write`, importing is fine)
  and take `PAIR_BAND`, `PAIR_BOXES`, `SEAM_X`, `METALS` and `ring_band()` from it; the constant
  `PAIR_BAND` is the authority. `art-source/icons-wear/pair-band.png` is the same step map shown in
  five greys (darkest step 0 to lightest step 4; `s` as step 1, `S` as step 0) with the two boxes as
  faint red frames, a picture for checking, not for reading. Each ring's identity comes from its
  single PNG, not from `GEMS`: crop the box x 4 to 10, y 1 to 7 from `icon-forge-<ring>.png` and keep
  only the pixels that differ from `ring_band(<metal>)` at the same place (the rest is band). At
  IR13a3 the PNGs still equal the script output, so `pair(a, b)` gives the same result; once a single
  is hand edited, compose from the PNG.
- Boots share one step map (`BOOT`, side view, toe right, the opening at the top) recoloured per
  boot, then one detail each; the ring box is a hand placed map.
- Before the freeze, `--write` wrote `art-source/icons-wear/icon-<name>.png` for the 21 singles, pastes only
  those cells into `items-wear.png`, and writes `pair-band.png` (the pair step map in greys, the two
  boxes as faint red frames) and `pair-preview.png` (4 sample pairs).
- `compose_pairs.py` (IR13b): composes the 91 pair cells of `items-wear.png` from the single PNGs by the
  rule above (pair band, A's identity in box A, B's in box B, each clipped to its 7 by 7 box); rewrites
  only the pair cells, safe to rerun, and writes `art-source/build/review/ir13b-pairs-3x.png` (91 at
  3x in 13 columns, a 1x strip under).
- `review_ir13.py`: the 21 cells before (git `HEAD`, or `--ref=<commit>`) and after at 3x on the
  slot colour, the 21 at 1x, then `pair-preview.png` at 3x, into
  `art-source/build/review/ir13a-wear-3x.png` (or `--out=<name.png>`).
- `items-wear.json`, `src/content/rings.json` and `src/content/boots.json` are never changed.

# Forage pickup icon redraw scripts (note 115, IR3)

- `draw_forage.py`: the 39 forage pickup icons by the icon drawing rules; maps in
  `maps_forage.py`, helper `art-source/icons-materials/redraw/iconmap.py` (imported, not copied).
  Writes `art-source/icons-forage/forage-<name>.png` only with `--write`. These pictures are also
  the pickups lying on the ground, so each keeps a dark outline in its own hue.
- The old `forage-seed.py` keeps its freeze guard (it skips files that exist unless `--force`);
  do not run it with `--force`, it would put the I2 pictures back.
- Repack only `art/nature/nature-forage` with `forage_icons()` in
  `scripts/art/export_glimpse.py` (import it and call only that function); restore any
  formatting-only change to `nature-forage.json`.
- `review_ir3.py`: before (commit b25f5b10) and after at 3x, and the new icons on a grass tile
  and a sand stand-in at 1x and 2x, into `art-source/build/review/ir3-forage-3x.png`.
- `review_ir3b.py`: the IR3b fix pass on nine icons, before (the PNGs at HEAD, or a commit given
  as the argument) and after (built from the maps) at 3x, and the after icons on grass and sand at
  1x and 2x, into `art-source/build/review/ir3b-fixes-3x.png`.
- `review_ir3c.py`: the same for the IR3c pass on two icons (razor clam, seaweed), into
  `art-source/build/review/ir3c-fixes-3x.png`.

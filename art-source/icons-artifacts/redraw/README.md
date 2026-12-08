# Artifacts sheet redraw scripts (note 115, IR12)

- `draw_artifacts.py`: the 42 icons of `art/items/items-artifacts.png` redrawn by the icon drawing
  rules on the IR5 shape kit (`art-source/icons-fish-goods/redraw/draw_goods.py`), with the
  helpers of the misc redraw imported from `art-source/icons-misc/redraw/draw_misc.py` (`box()`,
  `lines_on()`, `steps_of()`; that script is frozen and only imported). Two batches in sheet
  order: `--batch=a` is IR12a (the first 21, amber-fly to ice-bell, in `DRAW_A`), `--batch=b` is
  IR12b (the second 21, lamp-wick-tin onward, added to `DRAW_B`); `--batch=all` is the default (build only, see below).
  With `--write` it writes `art-source/icons-artifacts/icon-<key>.png` for the chosen batch and
  pastes those cells into `items-artifacts.png` in place; other cells are left alone.
- `review_ir12.py`: the cells of one batch before (git `HEAD`, or `--ref=<commit>`) and after at
  3x on the slot colour, then the batch at 1x, into `art-source/build/review/ir12a-artifacts-3x.png`
  (`ir12b-...` for `--batch=b`, or `--out=<name.png>`).
- `items-artifacts.json` and `src/content/artifacts.json` are never changed.
- Batch a is hand passed (IR12a2, 2026-12-08): its 21 PNGs and cells are the source now, edited
  with px. Never run `--write --batch=a` again; the script refuses `--write` for `--batch=a` and
  `--batch=all`, so batch b is written with `--write --batch=b` only.
- Batch b is drawn (IR12b, 2026-12-08): `DRAW_B` holds its 21 functions and its PNGs and cells were
  written with `--write --batch=b`.
- FROZEN since the shape pass on batch b (IR12b2, 2026-12-08), like the misc script: all 42 PNGs
  and their cells are the source, edited with px. `--write` refuses for every batch with a FROZEN
  message; the script stays as the record of how they were built. `review_ir12.py --cells=0,21-41`
  picks any cells by sheet index.

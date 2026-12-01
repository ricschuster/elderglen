# art

The game's picture sheets (note 115, `docs/design/115_sprite_sheet_pipeline.md`;
first used by note 119, `docs/design/119_first_glimpse.md`).

- One folder per family: `art/<family>/<family>-<kind>[-<season>].png`.
- Beside each PNG sits a name file with the same name, `.json`:
  `{ "cell": [16, 16], "names": ["icon-carp", ...] }`. The names are the full
  texture keys the game asks for, in cell order, 16 cells to a row, filled left
  to right. Pictures smaller than the cell sit bottom centre.
- The boot scene loads every sheet and registers each named cell under its key
  before the code painters run; a painter skips a key a sheet gave.
- `tests/artsheets.test.ts` checks every name file: no duplicate names, and the
  PNG size must match the cell count.
- Debug menu, Art: the count of keys by source and the keys from sheets.
  Debug, "Glimpse art off" skips the sheets so the placeholders show (reload
  to apply).

# 154 The last furniture art

Status: going ahead (owner, 2026-12-29: "Lets go with the furniture in the order you suggested"). The rulings of note 130
stand: Stardew footprints, person height, festival pieces in the style of the people who hold the festival. The sizes and
uses below are Claude's.

## What is left

26 pieces still show as plain coloured squares. The priority list said 56: it had counted the 30 villager tokens, which
have had pictures since #1188 (`art-source/gifts/`). The tokens are not part of this note.

## Order

1. The workbench and the five catalogs (6).
2. The festival pieces, the Night Market's included (13).
3. The five small ornaments and the two story keepsakes (7).

Each set: first draw, a separate shape pass, an independent reviewer, fixes, then the owner's look.

## Sizes and uses

A piece that grows keeps its id. One that no longer fits where it stands in an older save goes to the stash (note 130, F1).
Every picture is `<id>-0`, with more turns and a `-lit` picture where the table says so.

| Piece | Footprint | Picture | Turns | Use |
| --- | --- | --- | --- | --- |
| workbench | 1x1 | 16x32 | 0 | station, as now |
| five catalogs | 1x1 | 16x32 | 0 | book on a stand, as now |
| gourd lamp | 1x1 | 16x16 | 0, lit | lamp |
| snow lamp | 1x1 | 16x32 | 0, lit | lamp |
| frost-glass candle | 1x1 | 16x32 | 0, lit | lamp |
| harvest bench, sleigh bench | 2x1 | 32x32, side 16x48 | 0, 1, 2 (3 mirrors 1) | seat |
| hay bale seat | 1x1 | 16x16 | 0 | seat |
| fireside chair | 1x1 | 16x32 | 0, 1, 2 (3 mirrors 1) | chair |
| warm rug | 3x2 | 48x32, turned 32x48 | 0, 1 | rug |
| frost shelf | 2x1 | 32x48 | 0 | shelf |
| market fireplace | 2x1 | 32x48 | 0, lit | hearth |
| winter wreath | 1x1 on the wall | 16x32 | 0 | wall piece |
| pine garland | 2x1 on the wall | 32x32 | 0 | wall piece |
| lantern string | 2x1 on the wall | 32x32 | 0, lit | wall lamp |
| spinning top, shell dish, tide bowl | 1x1 | 16x16 | 0 | ornament |
| feather jar, poetry book stand | 1x1 | 16x32 | 0 | ornament |
| steadfast lamp, green-glass lantern | 1x1 | 16x32 | 0, lit | keepsake that glows |

## Looks

- **Workbench:** human country oak, a thick scarred top with a vice and a few tools; not a table.
- **Catalogs:** one shape for all five, a thick book on a low stand, so that they read as a family. Cover and stand by
  people: Brimmer honey oak and brass with a hat; human oak and madder red cloth; elf pale grown wood, green, a leaf;
  dwarf grey stone, iron and brass rivets; wizard violet with a star and brass.
- **Festival pieces:** human country with Brimmer touches, as the village holds the festivals. Autumn is straw, oak and
  gourd orange; winter is pine, red wool and pale frost blue.
- **Ornaments and keepsakes:** each says whose gift it was (heart scenes of Pim, Wren, Thistle, Toby and Thalwen; notes 39
  and 63 for the two lamps).

## Built

- **Sizes and uses in the rules** (2026-12-29): the 13 festival pieces and the two keepsake lamps have their sizes,
  turns, kinds and glows; the wreath, garland and lantern string hang on the back wall. An older save's resized piece
  that no longer fits goes to the stash.
- **All 26 pieces drawn** (2026-12-29), 40 pictures with turns and lit ones: sources in `art-source/furniture/` (the people's
  folders, `festival/`, `ornaments/`), first draws `hand_f154a.py` to `hand_f154c.py` (they never overwrite). Each set had a
  shape pass and an independent reviewer; all are approved after four small fixes.
- **Seen in the farm house** by day and at night: `scripts/playtest/furniture-154-look.mjs`.
- **For later reviews:** the game shows furniture in each picture's own embedded palette (`export.py`), not in the `home`
  palette. Judged in `home`, the wood looks grey.

Waits on the owner's look: `furniture-154-game-day.png`, `furniture-154-game-night.png` and `furniture-154-a.png` in
`art-source/build/review/`.

# 132 Furniture sellers: each people's shop

Status: settled with the owner on 2026-12-13. Builds on note 130 (ruling 7: each people's
catalogue is sold by its people; F6b left the four non-Brimmer catalogues at the carpenter as
placeholder rows), note 10 (daily stock and catalogue), note 79 (shop hours) and the
2026-11-21 ruling that a counter's own service wins (the counter opens its one service).
Per ADR 0002 this follows the idea of Stardew's sellers, not their names or data.

## Stardew, as read from the saved Furniture page (2026-12-12)

- Robin (carpenter) and the travelling cart sell a random daily selection of furniture.
- Robin sells the Furniture Catalogue after the first farmhouse upgrade.
- Krobus sells the Wizard Catalogue and a few pieces of his own (the Monster Fireplace).

## Owner rulings (2026-12-13)

1. **Each seller sells its catalogue and a few fixed pieces of its own (Stardew).** The
   carpenter keeps the mixed daily stock of all five styles. Considered: a daily pick of each
   seller's own style (with the carpenter narrowed to Brimmer), the catalogue only.
2. **A furniture corner in each seller's room.** A few of the people's pieces stand in a
   corner by a stand or lectern; Action on the stand opens the furniture shop. The counter
   keeps its own service (the library counter still opens the gallery, the hermit still
   sells her elderfruit). Considered: the counter asks which service (Stardew, from memory,
   not checked), one stock screen with everything.
3. **The general store sells the human country set,** not the Outpost. This replaces "human
   country from the Outpost traders" in note 130 ruling 7. Considered: the road trader on
   visit days, Cuthbert's post counter.
4. **Every catalogue opens after house tier 1,** as the Brimmer one does. Considered: from the
   start at every seller but the carpenter (Stardew), a friendship step with the seller.
5. **Each corner always sells its own style's core set (2026-12-13, revisited after the five
   core sets were approved).** Full price at the corner; the catalogue after house tier 1 still
   gives free copies. The 15 fixed seller pieces are dropped: a style's seats, dressers and
   signature pieces wait for its later batch (note 130 ruling 6). S3 shrinks to the five stands.
   This replaces the "three fixed pieces" in Proposed and amends ruling 1. Considered: the
   catalogue only (nothing to buy before tier 1), the fixed pieces (Stardew: Krobus sells a few
   pieces of his own beside the Wizard Catalogue).

The sellers, from note 130 ruling 7 with ruling 3 here:

| People | Seller | Place | Hours |
| --- | --- | --- | --- |
| Brimmer | Tilda, carpenter | Sawmill counter | Sawmill |
| Human country | Odette, store keeper | General store, corner | Store |
| Elf | Aurelle, healer | Healer, corner | Healer |
| Dwarf | Dunmar, librarian | Library, corner | Library |
| Wizard | Rosmarin, hermit | Hermit's tower, corner | See Proposed |

## Proposed (Claude, not asked)

- **The carpenter needs no corner.** Her counter is already the furniture shop: the mixed
  daily stock, the Brimmer catalogue and the Brimmer fixed pieces in one list.
- **Superseded by ruling 5:** ~~Three fixed pieces a people,~~ always in stock at its seller. They are the first pieces of
  that style's later batch (note 130 ruling 6: couches, dressers, banners and small
  decorations), so they are new pieces, not core set ones: for each style a couch or bench, a
  dresser or chest, and one signature piece of the people (for example a Brimmer favour
  board, an elf grown arch, a dwarf anvil table, a wizard orrery, a human spinning wheel).
  They are not in the daily stock and not in the catalogue, so the seller stays worth a
  visit. Prices are placeholders in note 07.
- **The stand** is one piece of scenery per people in its style (a 1 by 1 lectern or stand),
  marked on the map as a service tile, with two or three of the people's core pieces placed
  beside it as fixed scenery.
- **Hours:** each corner follows its shop's counter hours and festival closures (note 79).
  The hermit has no shop hours yet: her corner opens 9:00 to 17:00 every day, and her
  elderfruit keeps its own rule.
- **The shop screen** is the existing one with a stock per seller: the three fixed pieces,
  then the catalogue once the house is tier 1 (bought once, as now).
- **Guests** buy at the corners as at any shop (note 109).
- The four "(placeholder seller)" catalogue rows leave the carpenter.

## Build plan (Claude, 2026-12-13)

- **S1, rules and data:** a furniture stock per seller (fixed pieces and catalogue), the
  catalogue rows moved off the carpenter, 15 fixed pieces as placeholder blocks, prices in
  note 07, tests.
- **S2, the corners on the maps:** a stand and its service kind in the general store,
  healer, library and hermit's tower, the scenery pieces beside it, the hours check.
- **S1b, core stock (ruling 5):** each corner stock lists the style's core set, then its
  catalogue at tier 1; the 15 fixed pieces leave `furniture.json`, note 07 and the tests. The
  carpenter keeps the mixed daily stock and the Brimmer catalogue and also lists the Brimmer
  core set (Claude, for the same rule at every seller; not asked).
- **S3, the art:** the five stands, by people, with the usual shape pass, reviewer and hand
  draw rounds; the corners drawn with the core pieces beside them.

## Open

- None. (The fixed pieces' names and kinds were dropped with them, ruling 5.)

## Built

- **S1 (rules and data, 2026-12-13; the fixed pieces were removed in S1b):** 15 fixed pieces were in `furniture.json` as placeholder
  blocks, three per style, marked `seller: true` (with `style` set, no `catalogue`). The flag
  keeps them out of `inDailyPool` and `catalogueStock`. `sellerPieces(style)` lists a style's
  three. `shopoffers.ts` has four new stocks, `furn-human`, `furn-elf`, `furn-dwarf` and
  `furn-wizard`: the style's three pieces, then its catalogue once the house is tier 1 and while
  not owned (`catalogueListed`). Buying runs through `shopBuy` (so guests buy as at any shop);
  a catalogue goes through `buyCatalogue`, the same as the carpenter. The carpenter lost the four
  placeholder rows, `carp-catalogue` accepts only `brimmer`, and the Brimmer fixed pieces join
  her furniture list. `ShopScene` titles each corner ("Odette's furniture corner" and so on),
  with one Buy button a row. S2 wires the stands on the maps.
- **S1b (core stock, 2026-12-13):** the 15 `seller: true` pieces and the `seller` field are gone.
  `sellerPieces` became `coreSet(style)` (the style's core pieces, not festival, keepsake, station
  or book), which `offerIds` uses for each corner stock, in data file order, before the catalogue.
  `carpenterStock(day)` lists stations, the Brimmer `coreSet`, then `dailyStock`, without repeats;
  `furnitureProblem` and `CarpenterScene` use it. `item-table.json` was regenerated.
- **S2 (the corners on the maps, 2026-12-13):** four service kinds, `furn-stand-human`,
  `furn-stand-elf`, `furn-stand-dwarf` and `furn-stand-wizard` (`src/core/furniturecorners.ts`,
  the kind to the S1 stock). Action on a stand opens that seller's furniture shop; the counters
  keep their own services. Each map has one stand (a solid fixture tile with a service marker) and
  two or three solid shelf tiles beside it as fixed scenery, from the maps' own placeholder
  fixtures (the stand is the counter tile, the pieces the shelf tile; real art is S3). Stand tiles:
  general store (6,26) with pieces at (3,26) to (5,26), the shelf run down to (3,25); healer
  (3,18) with pieces at (1,18) and (2,18); library (2,20) with pieces at (2,21) to (4,21);
  hermit's tower (2,14) on its shelf, with pieces at (1,14), (1,15) and (2,15). Each stand has
  two player tiles and leaves every aisle 2 wide (the interior reach gate). Hours: the store, healer and library corners keep their shop's counter
  hours and festival closures (`COUNTERS`); the hermit's corner has its own shop row,
  `hermit-corner` (keeper Rosmarin, 9:00 to 17:00, no closed day, open in rain), and her
  elderfruit counter keeps no hours.

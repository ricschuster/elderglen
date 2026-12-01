# 118. The tree set

Status: owner decisions 2026-11-30 (design session during the art work). Not built. It
replaces the rules side of note 117's "Trees" answer, which drew oak, beech, ash and birch
"in place of" the game's oak, maple, pine and mahogany and left the mapping open.

## Decisions (owner, 2026-11-30)

- **Four working trees in ring 1**, the same count as now (note 36):

  | New tree | Takes the place of | Tapper good | Notes |
  | --- | --- | --- | --- |
  | oak | oak | oak resin (as now) | Unchanged: the farm's tree, the Acorn. |
  | birch | maple | birch syrup (maple syrup's role, the sweetener) | Real birch syrup is thinner and a little tangy. |
  | Scots pine | pine | pine tar (as now) | An old world pine: orange-red upper trunk, a flat uneven crown that grows windswept with age. Not a cone. |
  | yew | mahogany | sap, daily (as now) | All of mahogany's rules carry over: player planted only, seed from the Secret Woods (daily stump and creatures, note 73), slow, 10 Hardwood when felled, no spreading, no wild yew. |

- **Beech and ash move to ring 2.** Their art (note 117, version 10) is kept and saved for a
  ring 2 region, where each brings its own good. They are not placed in ring 1.
- **Every tree can grow everywhere, weighted by area.** Each area leans to its own trees
  and the others turn up at a low chance (the owner understands Stardew to work this way;
  not checked). A starting weighting to tune:
  - Farm: mostly oak, some birch.
  - Forest: oak and birch, some pine.
  - Mountain: Scots pine and birch.
  - Riverside spots: birch.
  - Yew: never wild (as mahogany).
- **Ornamental trees:** the landmark oak (scenery, note 117) and the existing map
  `cosmetic` flag (note 36) are enough for now. Player ornamental trees can come later.

## Proposed, not yet decided

- **Seeds:** Acorn (as now), Birch seed (in place of Maple seed), Pine cone (as now),
  Yew seed (in place of Mahogany seed). Sell prices as now.
- **Ids and saves:** keep the tree kind ids stable where the tree is the same in role and
  rename for display only (as the Acorn kept `tree-seed`, note 36): `maple` shows as birch,
  `mahogany` as yew; or rename the ids with a save migration. Decide at build time.
- **Tap days:** keep note 36's numbers (oak 7, syrup 9, tar 5, sap 1; heavy tapper 3, 4,
  2, 1) until the sim says otherwise.

## Art left for ring 1

- The grown stages of all four are built (note 117): oak, birch, and since 2026-12-01 the
  Scots pine (`objects/pine.png`) and the yew (`objects/yew.png`), each with a structure and
  a shape pass, on the new `needle` ramp.
- Left: the growth stages for all four (seed, sprout, sapling, bush).

## Build left

- `src/core/map.ts` `TreeKind` and `TREE_KINDS`, `src/core/mahogany.ts`, `src/content/
  tapper.json`, `mahogany.json`, the item table names, the map weighting (Forest and
  Mountain maps place kinds now, notes 71 and 74), the wiki text, and the tree sprites by
  kind (now every kind draws the same placeholder in `src/scenes/art.ts`).

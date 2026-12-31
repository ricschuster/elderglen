# 165 The thick woods can be chopped

Status: built 2026-12-31, waits on the owner's look and play. Follows notes 72 (Forest) and 147 (wild areas' art). Build after note 164 (shade), which it needs.

## Why

Owner, in play, 2026-12-31: "just encountered trees I can't chop in the forest." Only the single trees (`tree` markers) could be felled. The
thick woods are tree cells of the `objects` layer: a solid wall, drawn with the same tree pictures, so a player cannot tell them apart.
Owner's choice: "chop all but the outermost trees."

Counted 2026-12-31 (trees drawn in the woods, about): Forest 600, of which 305 stand more than 4 tiles from the edge; delta 160 and 43;
Mountain 85 and 18; cove 47 and none; Quarry has no thick woods.

## Design

1. **Every tree is a real tree** except in the outer band, 4 tiles deep along the map's edge. Where the wood is a real tree it is a `tree` marker like
   any other: chop, stump, shake, tap, moss, seeds and regrowth all follow the rules there are.
2. **The ground between them opens.** Cells of the old wall that hold no trunk become normal ground, so a felled wood can be walked through.
3. **The outer band stays a wall** and looks as it does now. An axe on it says "These woods are too thick to clear." and costs no energy.
4. **The look stays:** with nothing felled the woods look as thick as today, the same kinds in the same places as near as the tile grid
   allows, with the deep shade under them. The shade follows note 164 when they fall.
5. **Nothing opens early.** With every tree felled, a player can reach no map exit, gated place, ledge top or far bank that they could not reach before,
   except by an open way that was there already. Where a wood is the only thing in the way, a strip of it stays solid or another
   barrier that fits the place (rock, water, a hedge) closes it.
6. **People keep their routes** and the services, signs and forage spots stay as they are.
7. **Old saves** get the new trees on load, never on top of something the player placed, planted or built, and never on the player.
8. **Which maps:** Forest, Mountain and delta. The cove's woods lie wholly in the band. The farm, Hearthwell and the Secret Woods stay as
   they are: the farm's woods are its edge, the village's frame it, and the Secret Woods are a closed clearing.
9. **Wood numbers:** the Forest holds about twice as much. Report the new total; the owner judges in play whether wood is too easy.

Considered: leaving the woods solid with a darker look and a message; leaving them as they are, with only the border as scenery (Stardew: its
saved wiki page says the common trees of its forest can be chopped; that its border is scenery is from memory, not checked).

## Built

`node scripts/maps/open-woods.mjs <map>` puts a tree marker of the drawn kind where each inner wood tree was drawn, opens the
wall cells more than 4 tiles from the edge and records them in the hidden tile layer `woods-open`. The painter picks the drawn
woods on the old cells, so the band is drawn as before. `layoutRev` stays: an old save gets the new trees once (`openOldWoods` in
`src/core/relayout.ts`, marked `woods` on the saved area).

| Map | Trees, before and after | Of them full grown | Wall cells, before and after | Wood waiting, about |
| --- | --- | --- | --- | --- |
| Forest | 345 and 712 | 277 and 644 | 3672 and 1701 | 5,300 and 12,200 |
| Mountain | 82 and 112 | 58 and 88 | 421 and 311 | 1,100 and 1,700 |
| Delta | 41 and 97 | 32 and 88 | 895 and 629 | 600 and 1,700 |

Wood waiting counts about 19 a full grown tree with its stump (note 72), young trees left out.

- A yew of the woods is a pine tree: no map places mahogany (note 36).
- Barriers: the flood fill (`tests/openwoods.test.ts`) finds no new exit, gate, service, ledge or bank on any of the three maps,
  so no extra strip was needed. On the delta the woods by the fisher's hut (x 39 to 53, rows 30 to 41) stay wall, since the owner
  approved that place as it looks.
- The floor under the inner trees draws in round the ones left (`deepFields` in `src/core/woodsfloor.ts`). The opened cells grow no
  meadow flowers.
- With the trees standing a player can weave between some of the trunks.
- Frame time in the thickest part of the Forest, in a headless browser: 7.5 ms before and 6.3 to 8.3 ms after (medians).

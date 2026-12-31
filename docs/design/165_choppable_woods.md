# 165 The thick woods can be chopped

Status: settled 2026-12-31, not built yet. Follows notes 72 (Forest) and 147 (wild areas' art). Build after note 164 (shade), which it needs.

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

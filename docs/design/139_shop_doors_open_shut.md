# 139 Shop doors: open and shut

Status: settled 2026-12-19 (owner rulings 1 to 3, then proposals 1 to 5 settled as written). Came out of the forge hut front in note 138 O1: the owner liked an open look, and
asked that every shop show from outside whether it is open.

## Today (note 79 "Shop hours", `src/core/villagers.ts` `shopState`, `src/core/shophours.ts`)

- Three states: **open** (counter serves), **door** (counter shut, the building can be walked into),
  **closed** (the door will not open; a line says why, for example "The smithy opens at 9:00").
- Doors lock only for the eight Hearthwell shops (`DOORS` in `shophours.ts`: store, smithy, sawmill,
  hatter, library, healer, inn, Outpost). The fisher, farmstead, elf house and forge keep counter
  hours, but their doors never lock (`shops.json`: forge and beach-stall have no door time).
- Going into any building needs the door opened (click or Action, `FarmScene.isWalkThrough`).
  Leaving is a walk through.
- Every building picture is one picture; no shop shows its state.

## Owner rulings (2026-12-19)

1. **The fisher's hut, forest farmstead, beach elf house and forge hut doors lock** by their hours,
   as the Hearthwell shops do (Stardew: shop doors lock out of hours).
2. **A door drawn open is walked through, no click.** When a shop's door is open (states open and
   door), stepping onto the door tile goes in, as leaving does. A shut door still needs the click
   or Action and gives the locked line.
3. **Door plus put-out props.** The building picture stays one picture. Open adds a small door
   overlay in the open state and a few small props set out in front while the counter serves.
   Considered: door only (too small a change, owner); a second full open and shut picture of
   each front (too much drawing, owner); no open look at all (Stardew, from memory, not checked).

## Settled details (proposed by Claude, owner settled all five 2026-12-19)

1. **States to pictures:** closed shows the door shut and no props; door shows the door open and
   no props (the keeper has gone home, the goods are in); open shows the door open and the props.
2. **Each people opens its own way:** Brimmer round doors stand ajar with the hat peg showing;
   the elf screen is drawn aside; dwarf double doors swing back against the stone (the forge
   hut's wide arch, note 138); human shutters fold back.
3. **Props by trade, decor size (16 by 16 to 32 by 32), separate sprites:** a sign board or a turned
   sign, goods on a bench or crates, an awning let down where a front has one. Reuse the item
   icons and decor where they fit; one small kit per people.
4. **Night lights (notes 129, 131):** a shut door with lit windows means home but closed; an open
   door after dusk casts a small light pool on the step.
5. **Which buildings:** every building with a counter and hours: store, smithy, sawmill, hatter,
   library, healer, inn, Outpost, fisher's hut, farmstead, elf house, forge hut. Not homes, the
   hall or the mine mouth. The quarry dwarf and the hermit's corner keep counter hours with no
   door lock (open air and the tower).

## Packages (proposed)

- **D1 mock:** the forge hut in both states in the note 138 O1 round (now). Drawn 2026-12-19 in O1
  round 2: `forge-hut-open`, `forge-hut-shut`.
- **D2 rules:** door times for the four outlying shops in `shops.json` (ruling 1), `DOORS` and the
  locked line for their maps, and the open door walked through (ruling 2); tests.
- **D3 art:** door overlays and prop kits per people, with each building's own art package
  (note 138 O2 to O5 for the outlying four; the Hearthwell eight as their own batch).
- **D2 built 2026-12-19:** `src/core/shophours.ts` keys `DOORS` by `"<mapId>:<exitId>"` (the eight
  Hearthwell lots plus `delta:fisher`, `forest:farmstead`, `delta:elf`, `mountain:forge`) and adds
  `shopDoorOpen`; `FarmScene.useDoor` locks any shop door by hours (locked line and `door.locked`).
- **D3 built 2026-12-19 for the outlying four** (fisher, farmstead, beach elf house, forge): door
  overlays and put-out props by shop state, see note 138 "O6 P2 built". Hearthwell's eight wait for their art.
- Walk-through rule: in the open air an exit that is a shop door with state `open` or `door` is
  walked onto with no click (`isWalkThrough`); a shut one still needs the click. Homes, barns and
  cabins keep the click. The four door tiles are not blocked, so stepping on them works.
- Door times are placeholders in `shops.json`: forge 20:00, beach stall 20:00; farmstead 18:00 and
  fisher 17:00 kept.

Since note 146 G24 every door that needs the click stops the farmer on the step in front of it
(`src/core/doorstep.ts`), so nobody vanishes behind the picture. Open shop doors still walk through.

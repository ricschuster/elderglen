# 134 The bed furniture holds the sleep spot

Status: settled 2026-12-13 (owner). Not built.

## What we have (2026-12-13)

Three bed spots that do not know about each other:

- **A fixed `bed` service marker** in `house.json` (`markers` at tile 40,36 for tier 0,
  `markers-t1` at 47,29 for tier 1; cabins the same through the house map). Action on it
  opens `BedScene`. `defaultBed` in `src/core/homes.ts` gives the tile.
- **The bed furniture** (note 130): the start set places an oak bed (`furniture.ts`, the start
  list); placed beds block movement and do nothing else.
- **The moved bed** (note 110 rule 1, note 85): in a session the owner's "Move my bed here"
  button on `BedScene` saves a wake tile in `cabins.beds`; `bedOf` and `wakeSpot` read it.

So moving the bed piece never moves where the player sleeps or wakes, and at tier 1 the sleep
label stands in the empty bedroom while the oak bed is in the start room (owner, from a shot of
the game, 2026-12-13).

## Owner rulings (2026-12-13)

1. **The placed bed furniture is the sleep spot.** Any bed piece in a home (house or cabin)
   is a place to sleep; the wake spot follows the bed the player slept in (note 110 rule 1
   still holds: wake where slept, pass-out to own home).
2. **Walk into the bed (Stardew, from memory, not checked).** The bed's footprint is walkable;
   stepping onto it asks "Go to bed?" (`BedScene`). Answering No and stepping off lets the
   player get up again without the question repeating while they stay on it.
3. **The fixed `bed` markers and the "Move my bed here" button are removed.** Moving the bed
   piece with the furniture tools is how a player moves their bed, in one and two player games
   alike. Only the home's owner may pick up or move a bed there (note 110's owner rule carries
   over to the piece).
4. **The last bed may be picked up.** With no bed in their home the player cannot go to bed and
   only passes out (2:00 or no energy); they wake on the floor at the old default tile of their
   tier (Claude's reading of the ruling: the `defaultBed` tiles stay as a plain wake coordinate,
   not a service).

## Proposed (Claude, not yet asked)

- **Wake tile:** the bed's pillow end tile (top row, left column of a turn 0 bed), drawn as
  lying in bed for the wake fade, then the player stands on the tile below the foot of the bed.
- **Which bed:** a home with two or more beds wakes the player in the one they slept in; after a
  pass-out, the owner's bed nearest the home's door.
- **Saves:** `cabins.beds` goes; an old save's moved tile is dropped (the bed pieces already
  hold the place). The start set's bed is placed where each tier's old marker was, so a new
  game sleeps where it did before; an old save keeps its pieces as they are.
- **Spouse and double beds:** the spouse sleeps in the player's bed when it is a double, else
  in the spouse room's own bed (note 12 behaviour checked in the build).
- **Playtests:** `touch.mjs` and `restart-day.mjs` walk into the start bed, read from the
  furniture state, not a fixed tile.

## Build plan

- **B1, rules:** `bedOf` and `wakeSpot` read bed pieces (`g.furniture`), the sleep check on
  entering a bed footprint, the no-bed wake fallback, `bedMoveProblem`, `moveBed`,
  `applyBedMove` and the `bed-move` intent removed; save migration; tests.
- **B2, scene and maps:** bed footprints walkable, the bed prompt on stepping in, the markers
  out of `house.json` (all tiers and cabins), `BedScene`'s move button out, the start bed
  placed on the old marker tiles; the touch and restart-day playtests.

## Built

### B1 rules (2026-12-13)

- `src/core/homes.ts`: `bedsIn`, `bedAt`, `bedHead` (the pillow tile), `bedPromptAt` (true inside a bed
  footprint of any home), `bedOwnerProblem`. `bedOf(g, owner, sleptAt?)` and `wakeSpot(g, map, sleptAt?)`
  wake on the head of the bed slept in (held as the bed's anchor tile) while it stands, else the owner's bed
  nearest the door entry, else `defaultBed(tier)`, kept as a plain no-bed coordinate.
- Removed: `bedMoveProblem`, `moveBed`, `applyBedMove`, the `bed-move` intent (room world and guest apply),
  `CabinBook.beds`, and the "Move my bed here" button in `BedScene`. An old save's `beds` is read and dropped.
- Owner rule (ruling 3): `home-pickup` and the local lift refuse a bed that is not the player's home, with
  "Only the one who lives here can move their bed." The last bed may be picked up (ruling 4).
- The room world's slept-in record is now the bed's anchor tile per player (map and tile), not just the map.
- Judgement calls: the head tile is top row and left column at turn 0, and turns by `TURN_FACING` (beds do
  not turn today, `turns` 0). The start bed's first slot tile is the anchor (40,36) so it covers the old tier 0
  tile (40,37, the `defaultBed(0)` tile; the marker object sits at y 36.x), but the `bed` service marker still
  blocks `canStand` there until B2 removes it, so for now the start bed lands on its old fallback (38,30).
- B2 must: remove the markers (then the first slot places the bed on the old tile; add a test that it covers
  `defaultBed(0)`), walkable bed footprints and the prompt via `bedPromptAt`, single-player slept-in tile into
  `wakeSpot`'s third argument, the lying-in-bed wake fade, and the playtests.

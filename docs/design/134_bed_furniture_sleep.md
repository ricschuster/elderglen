# 134 The bed furniture holds the sleep spot

Status: settled 2026-12-13 (owner). Built 2026-12-13 (B1, B2).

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

### B2 scene and maps (2026-12-13)

- `src/core/blocking.ts`: a bed piece does not block movement; every other piece still does.
- `FarmScene`: stepping onto a tile where `bedPromptAt` is true opens `BedScene` once. It does not ask again while
  the player stays on the bed; stepping off and on asks again. Arriving on a bed (a new map, a restored spot) does not
  ask. Action on a bed tile opens it too. The old `bed` service path is gone.
- `house.json`: both `bed` markers (`markers` and `markers-t1`) removed; no map has a `bed` service now (no cabin
  map had one of its own, cabins use the house map).
- Start bed: the old tier 0 tile (40,37) is a one tile niche at the south wall, so no 2x2 bed can cover it. The
  first start slot is now the south east corner of the room (anchor 38,35), with floor below its foot, then the old
  top left fallback. The test checks it stands within two tiles of `defaultBed(0)`.
- Morning: `standBelowBed`, `wakeStand` and `ownWakeStand` (`homes.ts`) give the tile below the foot of the bed
  (bottom row plus one, the head column), or the head tile when that is blocked. The single player records the
  anchor of the bed under them when they say Yes (`endDay`), stands there facing down, and the night record
  (`saveNight`) and the room world (`startOf`, pass-out, `sleptIn` wake, drop) use the same tile. A pass-out has no
  slept-in bed, so it uses the owner's bed nearest the door.
- Spouse: `spouse.ts` uses its own `SPOUSE_BED` route stop, not the removed marker or `defaultBed`, so it is left as
  it was.
- Playtests: `touch.mjs` and `restart-day.mjs` read the bed piece from the furniture state and walk onto its foot
  tile from below.
- Follow-ups: at tier 1 the start bed still stands in the start room, as before. The lying in bed and the wake fade
  were built on 2026-12-22 (below).

## The upgrade's bed (2026-12-22, coordinator, note 143; #1124)

- The first house upgrade brings a real bed piece. It stands where the map used to draw a double bed (anchor
  46,28, head on the back wall), and the drawn bed is gone from `house.json`. The start bed stays where the
  player left it. From then on the new bed is an ordinary bed: sleep, move, swap, take up.
- It is the bed of the player's people (`startPiece`), each of which is the only bed of that set. No new item,
  so sellers and catalogues are unchanged. A cabin takes the host's people's bed (a guest's body is not kept).
- A save already at tier 1 or above gets it on load.
- Once per home, kept as the world flag `bedroom-bed-<owner>` (`src/core/bedroombed.ts`, `giveBedroomBeds`).
  A home whose bedroom already holds a bed gets none. A blocked spot gives the nearest free place in the
  bedroom; with none, the bed goes to the host's pack or the furniture stash. Nothing is moved or removed.
- No rule needs a double bed for courtship, the wedding or children; the spouse keeps the mark beside the bed
  (48,30). The last bed may still be picked up (ruling 4).

## Lying in bed and the wake fade (2026-12-22, coordinator, note 143)

- On Yes the farmer is seen on the pillow while the light goes (450 ms), and again in the bed when the light comes
  back in the morning (600 ms and a short hold), then stands below its foot. The controls are held meanwhile.
- No new sprite pose: the standing farmer is drawn between the bed's picture and a copy of the bed's lower part
  (`scenes/bed-cover.ts`), so only the head and shoulders show over the cover.
- Seen in the browser with the oak bed. The other four beds have a cover height each and have not been looked at.
- Only in a game of one. A shared world keeps its own bed screen and shows no lying.
- A night ends once: the clock stands while the farmer lies in bed, nothing can be done from bed, and a second call
  for the same night is ignored (`core/onenight.ts`). A house finished in the night is drawn before the farmer gets
  up. Played by `sleep-edges.mjs`.
- **Action beside a bed (note 148, 2026-12-26):** Action on a bed asks "Go to bed?", from the tile beside it as well as on
  it; a new player's right click used to pick the bed up. The axe or pickaxe takes a bed up (rulings 3 and 4 stand).

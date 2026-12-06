# 127 Hearthwell town plan

Status: **settled** (owner, 2026-12-06). Where each building of note 126 stands in Hearthwell
and which roads lead to it. Replaces the lots and some streets of note 77 ("Built status
(2026-11-09, #661)"); the river, bridges, square, green and exits of note 77 stay. Built in
the village build (map JSON, doors, entries, villager routes), not before.

Drawn by the owner in the town planner page
(<https://claude.ai/artifact/SCEYiXv5jZHbTYrABCrd6v>, a sketch tool, not the source).

## Ideas behind it

- **The Outpost by the broken bridge** (owner): its natural place. The watch tower looks
  out on the ring 2 road; its door opens on the cart road where travellers arrive.
- **The Long Table in a special place a bit off the square** (owner): north on the island,
  at the head of the island avenue, which runs from its forecourt steps south past the
  square to the green.
- **The inn on the square** for road folk (note 126 ruling 4).
- **Brimmer town on the west bank**: store, hatter, sawmill, young adults' burrow on the
  cart road from the farm; the general store last before the middle bridge.
- **The smithy by the mountain road**, the shortest way to the mines and their ore; the
  dwarf library at the quiet west end of the north street.
- **The elf healer in the quiet south** by the river.
- The three burrows still stand apart (note 19, decision 14).

## Lots

Tiles, x and y of the top left corner, width by depth; the door is on the bottom row and
opens south onto the street below (note 77's rule).

| Lot | x, y | Size | Door | Faces |
| --- | --- | --- | --- | --- |
| general-store | 44, 52 | 10 by 8 | (49, 59) | Cart road |
| hatter | 18, 52 | 10 by 8 | (23, 59) | Cart road |
| burrow-young | 35, 55 | 6 by 5 | (38, 59) | Cart road |
| smithy | 39, 21 | 10 by 8 | (44, 28) | North street |
| library | 17, 21 | 10 by 8 | (22, 28) | North street |
| sawmill | 42, 66 | 14 by 10 | (49, 75) | Sawmill lane; takes in note 77's yard, the wheel at x 56 to 58 against its east wall (moved one tile east, SW2) |
| healer | 45, 82 | 10 by 8 | (50, 89) | South street |
| inn | 65, 44 | 14 by 10 | (72, 53) | The square |
| burrow-gardener | 66, 24 | 6 by 5 | (69, 28) | North street |
| burrow-retired | 64, 80 | 6 by 5 | (67, 84) | Retired footpath |
| outpost | 97, 52 | 12 by 8 | (103, 59) | Cart road, beside the broken bridge |
| stall-yard | 86, 52 | 11 by 8 | none | Cart road; narrowed from 17 by 6 to fit beside the Outpost |
| hall (Long Table and west wing) | 75, 6 | 20 by 10 | (85, 15) | Its forecourt |
| forecourt | 77, 16 | 16 by 3 | none | The island avenue; centred on the hall door |

- The hall picture is about 13 tiles tall on a 10 tile lot: its lot must start at y 3 or
  lower so the roof is not cut by the map's top edge.
- The hall and wing art is about 21 tiles wide over the eaves (LT2); the lot is 20.

## Roads

Changes to note 77's streets:

- **North street:** x 15 to 85 (was 0 to 89). Starts at the library, ends where it meets
  the island avenue. The stub west of the west avenue serves the library row.
- **South street:** x 30 to 70 (was 0 to 70). Starts at the west avenue; no dead end at the
  map's west edge.
- **Island avenue:** x 83 to 85, y 19 to 76 (was x 87 to 89, y 13 to 76). From the hall's
  forecourt south past the square to the green.
- **Unchanged:** the cart road (farm exit to the broken bridge, y 60 to 64), the west avenue
  (x 30 to 32), the mountain road, the sawmill lane, the south road, the farm road and the
  retired footpath.

## To keep in mind (Claude's notes, owner agreed 2026-12-06)

- **The square has only the inn on it.** It is the festival and market place; later it can
  take a fountain or a few market stalls so it does not read empty.
- **The walk from the farm to the hall is longer** than in note 77, about 40 tiles more. The
  hall is the bundles' destination, so it is walked often. Accepted for the special place.
- **The empty ground becomes landscape in the art:** the island's north east, the west bank
  between the north street and the cart road, and the land between the hall and the inn
  take trees, gardens and orchards. Woods round the hall help make it a special place.
- **Building it** moves lots, doors, `from_<id>` entries, interior exits and villager
  routes and schedules, and the tests that pin note 77's coordinates. One package in the
  village build, before the building art is placed.

## Built

2026-12-06, package TP1 (branch `build/town-plan`).

- **Moved:** all twelve lots, their shells, doors (`exit` markers), `from_<id>` entries and
  `lot-<id>` regions to the Lots table; the north street (x 15 to 85), south street (x 30 to
  70) and island avenue (x 83 to 85, y 19 to 76); the old outposts, hall and sawmill yards.
  Region `stall-yard` (86, 52, 11 by 8) replaces `outpost-yard`; `sawmill-yard` is dropped
  (the sawmill lot takes it in); `forecourt` (77, 16, 16 by 3) is new.
- **Followed:** the Help Wanted board is on the general store wall, the Orders and road news
  boards on the Outpost wall, the rain seller and trader stalls in the stall yard; the Outpost
  yard stage marks and the `hw:outpost-yard` area and place moved to the stall yard; the avenue
  trees moved to flank the new avenue; `villagers.json` place tiles; the tests and playtests
  that pinned note 77 coordinates. New test group "the Hearthwell town plan" in
  `tests/hearthwell.test.ts`.
- **Files:** `src/content/maps/hearthwell.json`, `src/content/villagers.json`,
  `scripts/drafts/gen-hearthwell-map.mjs` (record only), `scripts/playtest/{hearthwell,play,touch,bundles}.mjs`,
  `tests/{hearthwell,villagers,walkers}.test.ts`.
- **Not as written:** the committed map was patched in place, not regenerated (ADR 0014: the
  script is a draft and would drop hand edits). The hall footprint top is y 6, leaving 6 tiles
  above for the 13 tile picture, so no clipping; the art is not placed yet. The inn door and
  the hall door opened onto grass, so a 3 wide path (x 71 to 73, y 54 to 59) joins the inn to the
  cart road and the forecourt is paved; festival tiles on x 72, y 53 to 59 were cleared so the
  inn door stays reachable. The `keyframe-village.mjs` art positions still use note 77 tiles
  (follow-up with the art step).
- **SW2 (2026-12-06):** the owner moved the sawmill lot one tile east (lot 42, 66, 14 by 10, door and
  exit (49, 75), entry `from_sawmill` 49.5, 76.5) so its east wall stands on the bank at x 55 and
  the mill wheel (x 56 to 58) turns right against it. Ground, objects, collision and paths shifted
  one column; x 41 is grass again. The sawmill lane (y 76 to 77) still reaches the door.

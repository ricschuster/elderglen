# 152 Berry bushes

Status: settled 2026-12-29 (owner rulings below); see "Built" at the end for how far it is.

The owner, 2026-12-27: "great in Stardew". For a few days in spring and in fall the bushes of the valley hang full of
berries, and a shake brings them down. Until now salmonberries and bramble berries only lay on the ground, one at a time.

## Owner rulings (2026-12-29)

1. **Days (Stardew):** salmonberries on spring 15 to 18, bramble berries on fall 8 to 11.
2. **Where (ours):** the bushes of the village and of the wild maps, so that it is worth walking the whole valley.
3. **On the ground (Stardew):** salmonberries come only from bushes. Bramble berries also lie on the ground all fall.

## Facts from the saved Foraging page (read 2026-12-29)

- Salmonberries only on bushes, spring 15 to 18. Blackberries on the ground in fall, and on bushes fall 8 to 11.
- 1 foraging XP a berry. More berries a bush with a higher foraging level, up to 4 at level 12 to 13.
- The Botanist profession gives shaken berries the best quality.

Not on the page, so ours: the chance that a bush fills, and what happens to berries left hanging.

## Rules

| Rule | Value |
| --- | --- |
| Which bushes | The four leafy bush pictures already on the maps: `bush-a`, `bush-b`, `bush-small-a`, `bush-small-b`. Not the holly (`bush-c`), brambles or thickets, which are scenery. The tea bush keeps its own rules (note 97) |
| Filling | Each morning of the berry days, every empty bush has a 20 percent chance to fill. A full bush stays full until it is shaken. Placeholder |
| Shaken bushes | May fill again on a later morning of the same days |
| Leftovers | Gone on the morning after the last day |
| Yield | 1 berry, and 1 more for every 4 foraging levels: 1 at levels 0 to 3, 2 at 4 to 7, 3 at 8 to 11 |
| Quality | Normal, so the berries stack; the best quality with Botanist |
| XP | 1 foraging XP a berry, no energy, no tool |
| Full backpack | Refused, and the berries stay on the bush |
| Two players | The berries belong to whoever shakes the bush first, as with goods on the ground (note 109) |

## How it looks and plays

- A full bush shows its berries, so the player sees from afar which one to walk to: salmonberries orange, bramble berries
  dark purple with a light glint.
- The Action button beside it, or a tap, shakes it. The prompt reads "Shake the bush". An empty bush gives no prompt.
- The bush rustles, the berries are gone from it, and the news line shows what was picked.

## What it changes elsewhere

- **Spring Foraging bundle:** asks for 4 of 6 goods. The other five can be found all spring, so nobody is held up.
- **Forage tables:** salmonberry leaves the delta's marsh table and the shared pool, the board's requests and the
  pet's seasonal finds. The farm cave's bats and the
  traveling trader are not changed.
- **Saves:** a list of full bushes per map. An old save has none and fills on the next berry morning.
- **Weather glass:** one tip in spring and one in fall tells of the berry days.

## Built (2026-12-29)

- Rules `src/core/berrybushes.ts`, numbers and days `src/content/berry-bushes.json`, the shake `shakeBush` in
  `src/core/actions.ts`. A guest's shake is the intent `bush-shake`, since the village has no world of its own.
- Pictures `art-source/scenery/bush-*-berries[-fall].png`, made by `scripts/art/berry_bushes.py` with every berry placed by
  hand on the approved bushes. An independent review asked for five moved berries, which are in. Waits on the owner's look.
- Debug stages `berries-hearthwell` and `berries-forest`; check in the game: `scripts/playtest/berry-bushes.mjs`.

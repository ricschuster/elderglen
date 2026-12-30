# Priorities: later items

Not read at session start. Open items that are not on the build list in `PRIORITIES.md`. The owner can ask for any of it;
show it when the build list is done. Checked against the code and the notes on 2026-12-29.

## Not built yet

1. **Villagers' own garments** (note 121, ruling 20): dress, apron, vest and overalls. The data holds each villager's
   `outfit`; all still wear the shirt and trousers.
2. **The hats' own pictures** (note 10): the 88 hats share one shape in different colours, in the hat box and on the farmer.
3. **The library gallery** (note 104): the reward at 60 donations, a key to a new hidden area, says "not built yet". It needs
   its own note. The librarian's lines are open too.
4. **The mine cart ride** and other minigames (note 11). The first festival games are built (ice fishing, seed hunt, hedge maze).
5. **The ancestors' shrine** (note 83): the old tree is not drawn on the farm. The owner still has to confirm the placeholders
   listed there under "Built status".
6. **Mine light on floors 71 to 79** (note 129): the colour is a placeholder, never compared with Stardew.
7. **Small art:** the cart is not drawn at Hearthwell's inn and on both farms, where a label shows; the Woodland farm's road
   and field look the same in spring and summer (note 147, R7).
8. **Tablet follow-ups** (#523) and the wiki's hosting and licence line (#910).
9. **Rings 2 and 3** (note 149, #5, #20, #176, #177). Settled in outline; left is that note's open list, starting with the
   stories of the road's houses. Building waits for M5.
10. **Real portraits** (note 15, decision 1; asked for again by the owner, 2026-12-29, for the shops): today every portrait is the
   head of the person's sprite, scaled up. Order (owner, 2026-12-29): a written sheet for each person
   (`docs/portrait-sheets/`, Odette's is the pattern), then Claude's portrait at 64 by 64, then the owner's pencil drawings
   in their place as they come. The shop keepers first (names in `src/content/shop-keepers.json`), then everyone else; the shops, dialogue,
   Social page and guide all draw from `src/scenes/portrait.ts`, so one change there reaches them all.
11. **Design: footprints that follow the farmer** (owner, 2026-12-30). Note 120, "Footprints", has the start: they show where
   the player walks and fade over time (Stardew, as the owner describes it there). Never built. The painted ones on the winter
   roads are taken out. To settle: which ground takes them, how long they last, and whether villagers, animals and other
   players leave them too. This is item 37 in the parked art polish below.

## Layout track leftovers (note 81)

- The layout page (`/layout.html`, note 87) waits for the owner's look. One known gap between maps is listed in
  `KNOWN_PAIR_GAPS` (`secret-woods`, exit `to_forest`).
- The owner's call on the `AISLE_EXCEPTIONS` lists (narrow aisles inside).
- Crossing times and path widths, judged by hand while playing.
- Tablets as hosts: the jam rule with people walking, and battery drain (note 53, M4).

## Parked art polish (owner, 2026-12-04)

Parked behind the biggest payoff art list (archive, 2026-12-29). Older than the wild areas' art (note 147), so check each
against the game before taking it. From note 120 and handoff
2026-12-04b: young oak and birch winter redraw in the bold style plus shape pass; 36 conifer
snow; 37 footprints; 38 small details; bracken; summer and spring flowers; spring leaf tips;
shadow strength on grass (alpha 0.38) and square strip ends; hedge and chest shadows; winter
stumps and logs on the grey bark ramp; frost tips on grass; one squared drift corner; drifts
and shadows checked off the farm map. Code: `shadowShape` and `SHADOW` in `src/core/shadow.ts`
are only used by tests.

## Parked M4 and spouse build list (2026-11-29, not started)

Guest `worldfx` drift (quests, achievements, guide, wallet); guest letters beyond the Feast
letter; a guest's villager spouse in the cabin (spouse room, children, divorce chest, other
players at the wedding); M4 leftovers (guest animals, guest shop by hand, guest pile pickup,
camp chest, villager lock, which needs guest courtship); small fixes (pier gate tile, chest
colour repaint, the pearl with one free slot); file saves before release. The spouse and M4
items stop on design gaps.

## Leftovers and housekeeping

- Note 106, item 4: content tables to JSON (M3d), bundle code splitting, linting `scripts/`.
- Notes 45 and 60 open items, barn stall wing, note 54 answer sheet.
- Local LLM trial (owner, 2026-11-29: parked, revisit when appropriate). A script for bulk text drafts that the owner reviews
  anyway, not a sub-agent and not for art. The machine has an RTX 3090 (24 GB); Ollama holds `qwen3.6:27b`.

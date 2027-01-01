# Priority list archive

Not read at session start. The full `PRIORITIES.md` as it stood on 2026-11-11 (before the
slim-down), kept for history: finished steps, built-status detail and the session log.
The live list is `PRIORITIES.md`.

---

## Design priority list

The single live copy. Read it at the start of each session, and update it in
the handoff pull request (tick off what is done, reorder, add). Do not copy the
list into handoffs; link here instead. Set by the owner on 2026-11-06 (handoff
2026-11-06p) and updated since.

Start each session by showing the owner this list (the open items in order, and the
layout and tiles track) and asking which item to take (owner, 2026-11-11).

## Milestone order (ADR 0012, 2026-11-08)

M3 (close out: the owner's play), M3b ring 1 systems (fishing, combat, villagers,
horse, building placement #611, cask, dye vat and greenhouse built), M4 multiplayer, M3c story
and ending, M3d polish, then M5 and M6. The list below is the design order within
that. The map areas (notes 71 to 78) are M3b too since 2026-11-08 (owner). Filed
work packages: #595 to #604, #611, #636 to #646 and #649 (map areas).

## Open, in order

1. **Completion tracker (#196). Built 2026-11-08 (PR #573).** Counters for
   friends, slayer, gallery and elderfruit are locked at 0 until their
   systems exist (fish went live with fishing slices 1 and 2, #595). The top-level menu entry and the day-end recheck are done
   (#586), and `noteCooked` is called now (#593). Summit slices 1 to 5 are built (achievement, hat, mail furniture, lamp, letter, the steward's call, the hall scene `SummitScene` with placeholder lines). Left: the real lines and art with the voice sheets (the valley summit waits for ring 2), a look at the scene in a browser, and a look at the layout
   in a browser. "Items crafted" counts only buildable recipes (owner, 2026-11-08).
2. **Story spine (started 2026-11-08q; ring 1 part nearly done).** The warden head
   and her staged reveal (#177), the sea elf and Homeward pin (#176) and the
   hermit witch Rosmarin (#178) are settled bar small items. The third
   community project (#5) is NOT part of this: it is centre 3 in ring 3 (M6) and
   waits for ring 2 (#20, M5), so how the warden head's old line matters to the
   ending is parked there (owner, 2026-11-09). Below Special Orders
   (2026-11-06): nothing in slices 1 to 3 needs it, and it is only needed
   before slice 5 (note 33), alongside the heart events. Owner put it before art.
2b. **Ancestors' shrine and evaluation (note 83, drafted 2026-11-11).** Settled: the
   shrine, 20 points, Stardew's candle cuts, the statue, the three ancestors, the
   scene lines and Oriel's letter, the Diamond as a gem below the Glimmerstone. Left: the
   Diamond's name, art and drop rates (SC-135), the shrine's tiles under the old tree
   (farm layout, #776), the scene's shots, and the camp chest's exact items by floor
   (note 22). Nothing built.
3. **Map areas** (notes 71 to 78, M3b, owner answers recorded 2026-11-08). One
   note per unbuilt area. Recommended build order, from note 71: contract
   additions (#636, ten of them, built) first, then Forest part 1 (#637, built
   2026-11-09: map, lake and its six fish, six groves with regrowth, forage and the
   onion bank, and the farm's north exit; area worlds in `core/areas.ts`, see note
   72 "Built status"), Secret Woods (#639, built 2026-11-09 with the massive log,
   six daily stumps and forage; the carpenter's Hardwood sale is gone; the pond's
   fish and the statue wait for the fish and elderfruit slices, note 73 "Built
   status"), River delta with the Beach (#640, built
   2026-11-09: map with marsh lake, channels and sea, the farm's south exit, the
   fisher's hut and counter, delta forage and tide pools, the 300 wood footbridge;
   the ferry, the Hearthwell exit, pots and the legend wait, note 75 "Built status";
   it unblocks #596), Mountain (#642 built 2026-11-09: the map, the lake and
   river, pines, rocks and forage, the Forest exit, and the rockfall and mine mouth
   that moved the Mines door off the farm; #643 built 2026-11-09: the forge hut with
   the smith's counter moved from the mine hall, and the stonekeeper's yard, note 74
   "Built status"; lamps wait; #649 built 2026-11-09: the Quarry map, the mended bridge,
   regrowing stone and ore and the dwarf's camp, note 78 "Built status"), Forest part 2
   (#638 built 2026-11-09: the farmstead and keeper's counter that now sells young animals
   and hay, the hermit's tower and the Wanderer's camp; names, the hermit's stock and
   the paddock animals wait, note 72 "Built status"), Lake cove (#644 built 2026-11-09: the cove map, the ferry on the delta, the Water room gate, 8 cove fish, forage and the treasure chest; the Hearthwell Carp legend is built since (#596, 2026-11-10, with the four other legends, note 21), and the gate opens when the Water room bundles 13 to 18 are done (built 2026-11-10, note 21), note 76 "Built status"), Hearthwell shell (#645 built 2026-11-09: farm, Mountain and delta exits, the 12 buildings as solid exteriors, the hall and sawmill doors moved off the farm, store, smithy and Outpost board stand-ins; note 77 "Shell built") and interiors (#646 built 2026-11-09: eleven interior shells, the ten shut doors open, store and smith counters moved inside, no people; the farm keeps its own counters pending an owner decision, note 77 "Interiors built"), Beach
   elf (#641 built 2026-11-09: the cottage, its room and the Homeward pin stall as a stand-in counter at a placeholder 1,500,000g, not gated by hearts; note 75 "Elf's house built"). Changed order since the draft: the Quarry
   is new at step 4b and the maps moved up from M3c. Owner decisions 2026-11-09 (after the builds): farm counters removed (#707, #710), forge hut ungated, smith screen split with weapons bought at the dwarf (#708, #711), geodes not bought (#712). Open design items left:
   none on Hearthwell's river layout (built as terrain in #661, 2026-11-09: the map file with arms, bridges, streets and 12 reserved lots, no buildings, note 77 "Built status"). The cove treasure spot is settled.
4. **Art direction and audio plan.** Character art (note 15), ruined and
   restored hall rooms (#335), and the placeholder swap. No audio note exists
   (audio plan: #527).
5. **Ring 2 shape and travel** (#20, M5). Parked until slice 3 is played.

## Layout and tiles track (note 81, set 2026-11-11)

The shared rules for the map, festival, mine and interior layouts are in
`docs/design/81_layout_shared_rules.md`. Task order, with what gates each step.
Art waits for M3d (ADR 0012).

Design, can start now:

- Step 1: Farm layout. **Done 2026-11-11, owner checked** (note 55, Tiled draft in
   `docs/design/drafts/farm-draft/`, build issue #776). Unblocks the farm map, the
   farmhouse and the cabin interiors.
- Step 2: Festival spots for the other eight festivals (note 80 item 3, note 82), with 8
   player start spots as well as the villager spots. **Locations settled 2026-11-11**
   (note 82: only the Showing on the green). Attendance, hours and getting there are
   settled. Spots drafted for the Harvest Showing (green), Midwinter Feast (hall and
   square), Cake Day (inn lane) and Seedswap (Forest clearing, with a seed hunt) and
   Lamplight (Beach, lantern floating) and Frostday (Forest lake, ice fishing contest).
   Hollow Eve (hedge, villagers in wall niches) and the Hat Parade (out-and-back march on the
   street) drafted 2026-11-11, so **step 2 is done, owner checked 2026-11-11** (Hollow Eve niches accepted; the Hat Parade march is auto-play, +20 friendship). Festival areas are shut
   until opening (note 82 decision 12).
- Step 3: Heart events and spouse routes. **Done 2026-11-11** (note 84, build issue #600): events need the
   person on the map by route, the spouse keeps their village job, one shared room and
   outside corner, the wedding on the festival green. It adds no interiors. Left for the farm: the corner's
   tiles (note 55).
- Step 4: Interior layout notes, a Tiled draft of one pilot interior first. **Drafted
   2026-11-11** (note 86, drafts in `docs/design/drafts/interiors-draft/`): the general
   store pilot, the one-room hut and the inn, from 13 saved Stardew interior images.
   Owner checked 2026-11-11: 2 wide entry for every interior, home behind the shop, two
   gated bedrooms, and the general store pilot as an irregular 31 by 31 plan (not a
   square). Owner answers 2026-11-11: all six
   shops get a full home, Stardew sized, burrows with several rooms. **Batch 1 done, owner checked
   2026-11-11** (sawmill, healer, smithy). **Batches 2 and 3 done, owner checked 2026-11-11** (library, hatter,
   farmstead keeper; the three burrows). **Batch 4 done, owner checked 2026-11-11** (tower, Outpost and its rooms, forge, elf's house, inn redrawn, fisher hut with a ladder to a loft bedroom). **Step 4 is done**: every interior in note 86 has a checked plan.
- Step 5: The layout page design note (dev server, objects and block-out regions, saves
   to the map JSON after the contract checks; note 81 decision 11). **Drafted 2026-11-11**
   (note 87): viewer, object edit and save, block-out brushes, warnings, pair view, built in
   five slices. Small points decided (owner, 2026-11-11); next: file the slice 1 and 2 issues.

In parallel, the owner:

- Step 6: Hands-on play of the built areas, to check the placeholder metrics (paths 2
   wide, doors 1, 60 s on foot and 30 s on the horse to cross) and feed the
   valley layouts.

Build, small:

- Step 7: The layout page, before the valley and festival layouts.
- Step 8: Wait for the M4 spike: how a jam between blocking players is freed, and
   whether a tablet host needs several maps in memory (could change the
   120 by 120 cap).

Layout work, by track:

- Step 9: Valley maps, area by area in the order of note 71, after step 6.
- Step 10: Festival layouts, from step 2.
- Step 11: Farmhouse and cabin interiors. **Drafted 2026-11-11** (note 85, Tiled draft in
    `docs/design/drafts/house-draft/`): the shared spouse room right of the bedroom from
    tier 1, the hall, fixtures and marks, the furnished nursery, wider connectors and three stairs from the Stardew screenshots, all eight renovations, a picture per tier and per renovation, the farm's spouse corner, the cabin as the
    farmhouse map. Owner checked 2026-11-11 (round 3: three openings widened to 5 rows, frame shift accepted, renovations in M3b); build issues next.
- Step 12: Mines, after combat's leftovers (#598: boots, special floors, lamps, rest-camp
    supplies, rare creatures).

Art, in M3d:

- Step 13: The `above` layer and seasonal tilesets in the scene, just before the swap.
- Step 14: The owner's 5 to 10 reference images, then a style sheet in rounds.
- Step 15: The licence ADR for any non-code generated art.
- Step 16: The art swap: the owner draws characters, portraits and some special items;
    Claude generates terrain, props and buildings.

**Done (#639, 2026-11-09):** the carpenter's temporary Hardwood sale was removed
with the Secret Woods (six daily stumps and the log). Mahogany was reopened 2026-11-10: player-planted,
seed from the Secret Woods (note 36 "Mahogany"), built 2026-11-10 (#724) except tapping and the monster drop.

Session 2026-11-11 part twenty-five (handoff 2026-11-11z): design only. Step 5, the layout page, is drafted in note 87 (five build slices). Small points decided. Next: file the slice 1 and 2 issues, then build.

Session 2026-11-11 part twenty-four (handoff 2026-11-11y): design only. Owner checked batches 2 and 3; batch 4 drafted (note 86). Step 4 done, owner checked. Next: step 5, or build the interiors.

Session 2026-11-11 part twenty-three (handoff 2026-11-11x): design only. Batch 3 drafted (the three burrows, note 86). Next: the owner checks batches 2 and 3, then batch 4 (huts, tower, Outpost rooms, inn redrawn).

Session 2026-11-11 part twenty-two (handoff 2026-11-11w): design only. Batch 1 interiors owner checked; batch 2 drafted (library, hatter, farmstead keeper, note 86). Next: the owner checks batch 2, then batch 3 (the three burrows).

Session 2026-11-11 part twenty-one (handoff 2026-11-11v): design only. Owner answers on homes, sizes, rooms and bedrooms for the other interiors (note 86); batch 1 drafted (sawmill, healer, smithy) with a kept generator (`gen.py`). Next: the owner checks batch 1, then batch 2 (library, hatter, farmstead).

Session 2026-11-11 part twenty (handoff 2026-11-11u): design only. The general store pilot is owner checked as an irregular 31 by 31 plan (note 86). Next: draw the other interiors (smithy, sawmill, hatter, library, healer, farmstead, burrows, huts), each with its own layout, then step 5.

Session 2026-11-11 part nineteen (handoff 2026-11-11t): design only. Step 4 is drafted in note 86 from 13 saved Stardew interior images: the general store pilot, the one-room hut and the inn. Owner round 1 (same day): 2 wide entry for every interior, the home behind the shop (Stardew), two gated bedrooms, so the pilot is redrawn as an irregular 31 by 31 plan (owner: not a square). Next: the owner looks at the redrawn drafts, then the other interiors' plans (each building its own layout), or step 5.

Session 2026-11-11 part eighteen (handoff 2026-11-11s): note 85 owner checked (door 2 wide, frame shift accepted, renovations in M3b, three openings widened to 5 rows), build issues #832 to #838 filed, the 33 cask cap removed (SC-144). Next: step 4 or 5, or the house build.

Session 2026-11-11 part seventeen (handoff 2026-11-11r): design only. Step 11 is drafted in note 85 with a Tiled draft: the spouse room right of the bedroom from tier 1, the farm corner at x 70 to 71, y 4 to 11, the cabin is the farmhouse map. Next: the owner checks the sketch, then step 4 (a pilot interior) or step 5.

Session 2026-11-11 part sixteen (handoff 2026-11-11q): design only. Owner checked the festival tiles, then step 3 is settled in note 84 (heart event presence rule, spouse routes, wedding on the green). Next: step 11 (farmhouse and cabin interiors, with the spouse corner and bed route) or step 4 (a pilot interior).

Session 2026-11-11 part fifteen (handoff 2026-11-11p): design only. Festival spots for Hollow Eve (everyone in the maze, in hedge niches so no one blocks) and the Hat Parade (walk the route in the line) are drafted in note 82, which finishes step 2. Next: the owner checks the tiles, then step 3 (heart events) or step 11 (farmhouse and cabin interiors).

Session 2026-11-11 part fourteen (handoff 2026-11-11o): design only. Camp chest items by floor, the Last Seat needs all 23 others, coop and barn heaters, infested floors, the ring 1 ending scene and bundles 20, 24 and 26 are settled (#819 to #821). Next session: festival spots for Hollow Eve and the Hat Parade (step 2).

Session 2026-11-11 part thirteen (handoff 2026-11-11m): questions and fixes. The touch toolbar is a left column (#813); owner answers on special floors, the camp chest, lamps, the heater, year two and the ring 1 ending are in notes 22, 23 and 63 (#814); bundles 3, 6 and 22 built (#815). Open: the camp chest item, the Last Seat gate, bundles 20, 24 and 26, the ending scene text. Next: more design questions, then the builds they unblock, then play the tablet.

Session 2026-11-11 part twelve (handoff 2026-11-11l): a build session, eleven PRs (#801 to #811): villagers with schedules, friendship and gifts, festival data and the shut rule, heart events and their runner, boots, rod trash and the recycler, animal professions, the Last Seat bundles, villagers drawn in the scenes. On the tablet, unplayed. Design is now the blocker for: year two rules, the ring 1 ending, the heater, rest camps, special floors, lamps, rare creatures. Next: play it, then Hollow Eve and the Hat Parade spots.

Session 2026-11-11 part eleven (handoff 2026-11-11k): festival spots drafted in note 82 for Seedswap (seed hunt), Lamplight (lantern floating) and Frostday (ice fishing contest); festival areas shut before opening (decision 12). Left: Hollow Eve and the Hat Parade. Design only.

Session 2026-11-11 part ten (handoff 2026-11-11j): the screen stays on and undimmed on the tablet (#791), and festival locations, attendance and spots are designed in note 82 (#792 to #796) for the Showing, Midwinter Feast and Cake Day. Next: spots for the other five festivals, or the farmhouse and cabin interior (step 11).

Session 2026-11-11 part nine (handoff 2026-11-11i): the Action button is obsolete in tap-to-move (#789, note 27): tap a ripe crop, forage or fruit to pick, tap the farmer to eat or get off the horse, tap the horse to mount. Built and on the tablet; harvest, eating and the horse by tap not yet played. Next: play them, then the tablet frame rate, rerun the playtests, replay a full game.

Session 2026-11-11 part eight (handoff 2026-11-11h): tap uses the held tool (#786) and five save slots (#787) are built, merged and on the tablet. Not built: export and import per slot (Options has none). Next: tablet frame rate on the dense farm, rerun the playtests, replay a full game.

Session 2026-11-11 part seven (handoff 2026-11-11g): first tablet play. Doors, bin, seed drag and the farm-choice preview are fixed and merged (#782 to #784). Designed, not built: tap uses the held tool when it fits (note 27) and five save slots (note 52). Next session builds both, then looks at the tablet frame rate and replays a full game.

Session 2026-11-11 part six (handoff 2026-11-11f): the farm map is merged (#779) and the owner's first look is built (#780): walk-through exits, hoe and can on the own tile and by mouse drag, 250 trees and denser clutter. Next: rerun playtests on the denser farm, then festival spots (step 2) or the farmhouse and cabin interior (step 11).

Session 2026-11-11 part five (handoff 2026-11-11e): the real farm map is built (#776, merged as #779; note 55 "Built status").

Session 2026-11-11 part four (handoff 2026-11-11d): design only. The farm layout is settled and owner checked (note 55, Tiled draft in `docs/design/drafts/farm-draft/`, build issue #776). Step 1 of the layout track is done. Next: festival spots (step 2), or the farmhouse and cabin interior (step 11, now unblocked). Build order unchanged.

Session 2026-11-11 part three (handoff 2026-11-11c): design only. Issues #636, #640, #642, #659 and #526 closed and the overview refreshed. The layout and tiles shared rules are settled in note 81, and the layout track order is recorded above. Cabins are placed freely and players block each other (notes 53, 55). Next: the farm layout (note 55), then festival spots. Build order unchanged.

Session 2026-11-11 part two (handoff 2026-11-11b): design only. Night Market owner check done (Stardew-scale decor 200 to 1,000g, fireplace 15,000g, four fish, spots and layout accepted), note 54 is fully answered, snow is not rain, small leftovers settled (legends once a year, idle keys frozen to the tags in use, trader stock rotates). Next: the Night Market build (three-day span, solstice dates in data and tests), then festival spots for the other festivals, then #599. Build order unchanged.

Session 2026-11-11 (handoff 2026-11-11): design only. The Winter Night Market is designed in note 14 (six attractions, no boats, nine place hats over three years, spots for 18 villagers, a lit pier, four market-only fish). Next: the festival date and three-day span build task, then festival spots for the other festivals, then #599. Build order unchanged.

Session 2026-11-10 part eleven (handoff 2026-11-10o): design only. Reeve edits done, per-season routes for all 30 (note 80), solstice festivals (Lamplight Evening Summer 24, Midwinter Feast Winter 25) and a ninth festival, the three-evening Winter Night Market (Winter 16 to 18, note 14). Next: Night Market stalls and stock, festival spots with the festival maps (note 66), then #599. Build order unchanged. Festival data and tests need the new dates.

Session 2026-11-10 part ten (handoff 2026-11-10n): design only. Shop hours (note 79), default and rain routes for all 30 and weekday overrides (note 80) are settled. Next: season overrides and festival spots, then the reeve edits in notes 14, 50, 57 and 65, then #599. Build order unchanged.

Session 2026-11-10 part nine (handoff 2026-11-10m): design only. Villager schedules (note 79), all 30 names, all 30 birthdays and the reeve are settled. Next: shop hours, first routes, then #599. Build order unchanged.

Session 2026-11-10 part eight (handoff 2026-11-10i): note 54 question batch answered, Mahogany reopened and designed (#724). Build order unchanged.

Session 2026-11-10 part seven (handoff 2026-11-10h): the notes 09 to 62 audit is finished; stale status lines fixed, note 55 differs from the farm map and needs an owner decision. Build order unchanged.

Session 2026-11-10 part six (handoff 2026-11-10g): first pass of the notes 09 to 62 audit, stale built and unbuilt claims fixed in notes 22, 25, 31, 33, 34, 68 and 69; the rest of the audit is listed in the handoff. Build order unchanged.

Session 2026-11-10 part five (handoff 2026-11-10e): note 07 fixed against the code (PR #720) and about two thirds of the audit done; the rest is listed in the handoff. Owner decision still open: wheat, build it or leave it not built. Build order unchanged.

Session 2026-11-10 part four (handoff 2026-11-10d): second audit pass, note 07's numbers against the code, about half done and nothing fixed. Nine stale places in note 07 are listed in the handoff (aim reach, cast energy, rod gates, wheat, the Hardwood stand-in, the fertiliser term, tool upgrades, mines, geodes). Next: fix them in note 07 and finish the pass. Owner decision: wheat, build it or mark it not built. Build order unchanged.

Built shellfish pots (#596, 2026-11-10: place, bait, daily catch with junk, quality, XP, tracker, shop at the fisher; bundles 17 and 18 and the legends wait, note 21 "Built in slice 4, part one").
Built the fishing professions (Fisher, Trapper and the level 10 Angler, Pirate, Mariner, Luremaster, with the level 10 choice screen) and the Pearl Lobster on the rod (#596, note 21 "Built in slice 4, part two"). Left of #596: bundles 13 to 18, the legends, trash and the recycler.

Built the ring slots (#597, 2026-11-10: `core/equipment.ts`, glow and magnet rings, wearing screen from the hat box, magnet wired into pickup; boots, Defense and combat rings wait, note 37 "Built").

Built #660 (dye vat takes any plant from `src/content/dyes.json`, one colour each; Dyer's bundle ask unchanged; the six pot station waits on the clothing design, note 10).

Water room bundles 13 to 18 built 2026-11-10 (#596, note 21): the cove ferry can now open. Next in the owner's order: the five legends, then trash and the recycler.
Built the five legends and the crown (#596, 2026-11-10, note 21 "Built in slice 4, part three"): Hearthwell Rod and Water room gate, once a year, crown in the bar. Left of #596: trash and the recycler, water plants; open: once a year vs free repeat, the Valley King in the farm pond.

Session 2026-11-10 part three (handoff 2026-11-10c): consistency audit (#716, #717). Stale docs and labels fixed; owner decisions: one Special Orders board on the Outpost wall, ore at the Hearthwell smithy, the Dyer's bundle in the Guests' Board. Build order unchanged: pots (#596), Water room bundles, legends.

Session 2026-11-10 part two (handoff 2026-11-10b): verification and housekeeping only (PR #714). Every playtest script was run; four stale scripts fixed, no game fault found. Build order chosen by the owner: shellfish pots (#596), then the Water room bundles 13 to 18, then the five legends. None started.

Session 2026-11-10 (handoff 2026-11-10): the four open map decisions built (#710 to #712): farm counters removed, smith screen split, geodes not bought.

Session 2026-11-09 part four (handoff 2026-11-09d): orchestrated build of the rest of the map areas, one sub-agent and one PR at a time: #643, #649, #638, #644, #661, #645, #646 and #641 merged. Every map package on the list is now built to shell level. Next: the owner plays the new areas, then the note 54 question batch.

Session 2026-11-09 part three (handoff 2026-11-09c): orchestrated build of map areas, one sub-agent and one PR at a time: #636, #637, #639, #640 and #642 (first part) merged. Next: #649 (Quarry). (#643, the Mountain forge and yard, built after.)

Session 2026-11-09 part two (handoff 2026-11-09b): hermit witch Rosmarin and her fairy rings settled, #5 and the warden head's line parked for ring 3 after ring 2. Next: note 54 question batch, then ring 2 (#20) if the owner agrees.

Session 2026-11-09 (handoff 2026-11-09): warden head settled bar two items, sea elf Thalwen settled for ring 1, ADR 0013. Next: the hermit witch (#178), then #5.

Sea elf (2026-11-09, note 09, #176): Thalwen (was Ondrel, too close to Oriel), knew Oriel slightly, cannot say why she has not sailed home across the sea, travelling coat and half-packed trunk, cottage on the Beach dunes. Her unfinished business ties to a haven elf in ring 2 (a keepsake quest like Birdie's), voice dreamy and courteous, the pin comes from her trunk. Open: the haven elf's slot, the keepsake, whether she leaves or stays, the pin's price.

Warden head, two items left open (2026-11-09, note 09 open list, #177): (1) how her old line matters to the ending, to settle with the third community project (#5) and ADR 0013; (2) the exact stops, finds and ring 2 milestones for her three stage 5 errands. Tuning items (trail and gift values, shop list, token prices, board order list) wait for note 07.

Session 2026-11-08q (handoff 2026-11-08q): story spine started. The warden head's role is settled (knew Oriel, note trail, own board, carrier's mark, #177). Next: her open items (name, trail, look, board), then #176, #178, #5. #201 and #136 closed.

Session 2026-11-08p (handoff 2026-11-08p): Stardew checks, no build. Cask days match Stardew (#669), winter fish to match Stardew (note 21, fish not chosen), dye pots to follow Stardew and need the clothing and look design first (#660 waits). Owner chose #636 next.

Session 2026-11-08o (handoff 2026-11-08o): built #653 to #658 (PRs #662 to #667), all closed. Unplayed. Left from the 2026-11-08n batch: #659, #660 (waits on the Dye Pot page) and #661.

Session 2026-11-08n (handoff 2026-11-08n): second question round. Hearthwell's river layout is decided (note 77), the cast energy and the Quarry dwarf are settled, the dye list waits on a saved page. Build issues #653 to #661 are filed.

Session 2026-11-08m (handoff 2026-11-08m): owner answers to the open fishing, mines and Quarry questions, recorded in notes 21, 22, 24, 60, 73, 74, 77 and 78. They create build work (see the handoff). The Quarry's four questions are closed.

Session 2026-11-08l (handoff 2026-11-08l): a large building session (placement,
fishing, horse, mines, greenhouse, moss) and then the map area answers. Next
session starts by asking which item to take; recommended is #636, the map
contract additions.

Session 2026-11-08k (handoff 2026-11-08k): housekeeping, no design or build.
Note 70 stays unbuilt until the owner says go. A crop wish list is not designed.

Owner playtest, 2026-11-08 (after handoff 2026-11-08j): coop, barn, silo and
cooking were played by hand and work as far as the owner can tell. The silo
order that failed earlier now orders fine, so that report is closed. Not yet
played: the new axe pick-ups. The playtest scripts edited for four tool slots
are still unrun.
Closed after it: #531 and #521, and the M3-vertical-slice milestone. The coop
and barn leftovers (door tiles, art, heater, professions, incubator tile) are in
issue 618.

Session 2026-11-08h (handoff 2026-11-08h): the M3 split, hint box, debug menu
groups and the coop and barn drawing fix. No design work.

Built on 2026-11-08 (handoff 2026-11-08g, build session, nothing designed): the
collections menu row and day-end recheck (#586), the placeable furniture
catalogue (#587), a longer smoke script (#588), animals in three slices (note
23, #589 to #591: coop and barn tiers, chickens, ducks, rabbits, cow, goat,
sheep, pig, incubator, hay silo), the cheese press, mayonnaise machine, loom and
oil maker (#592) and cooking with a stove and eight dishes (note 24, #593).
None of it was played by hand. Not built: heater, animal professions, the
keeper, animal art, most recipes, cooking achievements. Next: a hands-on play of
coop, barn and cooking, then the Forest keeper design and animal art.

Built on 2026-11-08 (handoff 2026-11-08f, build session, nothing designed):
the completion tracker and collections page (#196, #573), geodes by band with
per-kind pools and dwarf sales (note 69, #574), the furniture catalogue at the
carpenter (200,000g after house tier 1, #575), festival maps for the Harvest
Showing and Hollow Eve (#576), the mail system with the hatter's letter (note
51, #577), mines floors 11 to 120 as digging only (#578), the Hearthsilver bar
and fifth tool tier (#579), flooring and wallpaper at the carpenter's (#580, owner: stays there), iron from
floor 26 (#582), the request board with delivery and gathering requests and the
errand achievements (note 50, #583), and the playtest bot fixes with a smoke
script (#333 done, #584). Many numbers are placeholders. Open questions are in
the handoff.

Designed on 2026-11-08 (handoff 2026-11-08e): geodes (note 69), festival maps
(note 66 addendum), fruit energy (SC-66 closed) and the completion tracker's open
points (note 39). Nothing built.

Built on 2026-11-08 (handoff 2026-11-08d): menu rows at touch size (#542), zoom
keys and pinch zoom (#543), playtest script fixes (#524), geode kinds as items
(#521), and the device pixel ratio settled as not needed (SC-72). Design item
added: a layout addendum to note 66 for the festival maps (Harvest Showing and
Hollow Eve maze) before they are built. Done 2026-11-08: the addendum is in
note 66. Geode drops and contents are drafted in note 69.

Built on 2026-11-08 (handoff 2026-11-08c): Artisan Goods calibration in the sim
bot (owner: accept year two, keep the 4000g sapling) and the tier 2 widening
(#550). Next: pick from the list above, the completion tracker (#196) design
note first. Tap-to-move on a tablet is still unplayed (#523).

Built on 2026-11-08 (handoff 2026-11-08a): tap-to-move as the default tablet
scheme (#546), button-only shops (#545), tool reach 1 (#547). Queued from owner
answers: larger tier 2 kitchen and bedroom (needs a note first), Artisan Goods
calibration in the sim bot, and the placeholder comparison against Stardew.

Built on 2026-11-07 (handoff 2026-11-07j): window canvas (#520), growing house
interiors with tiers 2 and 3 and the cellar (#421, #286, #282), six parity fixes
(#521), Special Orders and debris (note 65), axe ladder, ore bin and storms.
Coop and barn (#531) wait on animals. Larger tier 2 kitchen and bedroom wait on
an owner call. Follow-ups: #542, #543.

## Build track (slice 1, note 33)

Owner asked for builds on 2026-11-07. Done: builds 1, 2, 3 (weeds, Fiber,
fertilizer, sprinklers with a minimal crafting screen), 6 (mines part 1),
7 (machines and recipes), the six slice 1 bundles (#488), 5 (fruit trees
only, #487), 8 (hats, festival counters, furniture, #490 and #491) and 9
(Standard and Woodland, #489). Bundles 4, 9, 10 and 12 use spring and summer
stand-in pools until build 4.

Build 4 (fall and winter, #495), the fall and winter festivals (#496), the
dehydrator (#497) and the farm cave (#498) were built on 2026-11-07, so the
slice 1 build track is done apart from the leftovers below. Nothing built since
build 4 has been played in the browser yet.

Session e (2026-11-07, handoff 2026-11-07e) built the sim bot's full year,
quartz and the quality sprinkler, pickaxe tiers and the smith's upgrades, crafted
furnaces, chests and the workbench, Old Greencoat's door scene, the camp chest,
geodes, and slice 1's achievements with the hatter.

Smaller leftovers still open (tracked in #522): request board extras (star
counter and prize tickets, story quests, friendship pay, hand-in to the poster,
fishing, slaying and hello types, the journal Quests section), friendship mail, the Long Road and fish seed letters and the journal Mail
section, the placeable 0g furniture catalogue (note 10; the shop version is
built), festival maps beyond the first two (even-year maze and reward, the
gap's tell, other festivals, villagers' spots; need the village map, note 56),
storm strikes (slice 3), and the fruit bat and mushroom art. Done since: the
hatter's letter, the furniture catalogue (shop version), Hearthsilver grade,
and festival maps for the Harvest Showing and Hollow Eve. The axe ladder, the
mine hall's ore-only bin, Artisan Goods in the sim bot and weather-only storms
are built.

Session f (2026-11-07, handoff 2026-11-07f) fixed the first browser playtest
feedback: pickaxe repeat, click to open doors, name tags, the carpenter's Buy
button, the pale earth field (note 67), the furnace label and a sorted shop.
New leftovers (#524, and the shop rows in #522): update `scripts/playtest/` for
click doors, retire or repair the stale `gen-farm-map.mjs`, and decide whether
other shop rows buy only from their buttons.

Session g (2026-11-07, handoff 2026-11-07g) built the Android app (Capacitor,
ADR 0008) and installed it on three tablets. New leftovers (#523): play it on the
tablets, repeat the performance spike in the WebView, replace the placeholder
icon, and the tablet hosting plugin for M4.

Session h (2026-11-07, handoff 2026-11-07h) settled note 64 and answered most
of the Stardew checks register. New leftovers (#521), each from a register row: lift a
sprinkler with any tool (SC-48), picking up a working machine returns the input
(SC-50, SC-66), the bee house keeps its timer in winter (SC-50), fruit energy
per fruit (SC-52, SC-66), fruit bats leave any fruit in any season with the
nightly counts on the Cave page (SC-55), push a full chest with the axe or
pickaxe (SC-56), geode price per kind sold at the dwarf (SC-58, SC-67), and
count all gold received for the cave mark and money achievements (SC-54,
SC-61). The growing barn, coop and farmhouse interiors were settled later the
same day in note 68 (one map per building, unbuilt space black void, #525). Build
issues: #421 first (the tier layer loader and the merged house map), then #286
(tiers 2 and 3), #282 (cellar) and #531 (coop and barn). New register rows
SC-68 to SC-70 wait for the owner. Open register rows: #526.

Session i (2026-11-07, handoff 2026-11-07i) closed M2, filed the leftovers as
issues and settled the growing interiors (note 68). Session j built the next items.

## Remaining bundle work

Issue #181: the Last Seat numbers, the second-year rule and pacing. Issue #201
can close once the owner is happy with note 63.

## Done

- Window canvas design (note 64, 2026-11-06): no cap on the extra view, menus
  keep a centred 960 by 540 box, a separate UI size setting. Not built.
- Special Orders and seasonal debris design (note 65, 2026-11-06): board opens
  Fall 2 of year one, clock starts on acceptance, unique first reward and gold
  repeats, small capped rock and twig return each season but winter. Not built.
- Friendship loose ends (notes 61 and 62, 2026-11-06): six named universal
  loves, the universal hate list, the Midwinter pairing, the first eight
  people's draft lists and the scene commands. The first eight lists had their overlaps spread, and the three new items now
  have homes (Moonwool in note 23, the melon in note 14, the Glimmerstone in
  note 22). Still open there: final names for the three, the Harvest Showing
  scoring and the gem list. The other 22 people's lists and the heart event
  lists wait for their layer.
- Final game name (#138): Elderglen, ADR 0011. The register check is still open
  (USPTO, UK, Steam, app stores, .com).
- Bundle item pools and reward rebalance (note 63, 2026-11-06).

## Housekeeping

Tablet check (#336), note 45 and 60 open items, barn stall wing, note 54 answer
sheet.

- #877 placement steps 1 to 7 built (2026-11-12, #893 and the 2026-11-12i run): placed store, lights, rod, lamp-posts, heater, bombs and Forge goods. Artifact spots and gem nodes (#879) built the same run.

---

## Built 2026-11-12, sessions 7d and 8 (moved from the live list)

Session 7d: bundles 20, 24, 26 and the Last Seat gate (#869), gift tastes (#872),
elderfruit (#874), goods (#875) hand-in, #870 Crystalarium, #871 room rewards, notes 91 to 94.
Session 8: elderfruit seven sources and eat on receipt, burn can defeat, crusher uses the
Diamond, mine cart stop at the mine mouth; note 96 tailoring; note 89 decor kind; note 93
leftovers (cave-pool kind, pond hooks, report lines); #396 per-kind tree seeds; note 95 ring
combining and unforge; tapper art and Heavy Tapper; #877 icons; generators emit cart tiles;
the festival route layer and layouts (#876, note 82).

---

## Built 2026-11-12, session 9 (moved from the live list)

Owner answers taken and built: #874 audit (sources 1, 2, 4, 5, 6 were built; fish letter text
fixed); tapper crafted at Foraging 4 with the Heavy Tapper as the Rare Finds bundle reward
(SC-168); trainer rings (Defense +1 and +5, slime proof at 1,000 gloop, Sturdy band crafted at
Combat 1, SC-169); derived `hallRestored`; Hat Parade join cut-off 14:30; boots tailoring (SC-170);
regrow outside the farm as stage 3 and the `cosmetic` tree property (#396); ADR 0014 and the
generators moved to `scripts/drafts/`.

---

## Moved out of PRIORITIES.md on 2026-11-14

Decided 2026-11-12 (session 9): ADR 0014, committed map JSON is the source, generators moved to
`scripts/drafts/`. Elderfruit sources confirmed. Tapper crafted at Foraging 4, no shop; Heavy
Tapper is the Rare Finds bundle reward. Rings from the trainer and slayer goal; Sturdy band
crafted at Combat 1. Boots tailoring built. Regrow outside the farm 20 percent a night, stage 3.
Hat Parade join until 14:30. Hall restored is derived. Dye redo costs the six pot items.

Built 2026-11-12 (sessions 7d, 8 and 8b), all awaiting the owner's play. Bundles 1 to 26 can be
filled in code; the exit test needs the owner's play. Detail is in the notes' "Built status",
the 2026-11-12l, 2026-11-12m and 2026-11-12n handoffs and `PRIORITIES_ARCHIVE.md`.

Decided 2026-11-12 (session 10): Crabshell ring is the Rock Crab 60 reward; Bug Meat added (Sturdy
band, Icicle Hopper reward); Cordelia's 4 heart event unlocks tailoring; Heavy Tapper twice as fast
(saved page, SC-168); finds count only toward "catch N fish", algae soup is a pond reward only, aged
roe in the jar; tea bush crafted (note 97); Cake Day points 60/90/120; hunt prize Straw Boater plus a
yearly rare seed; keepsake lantern placeable. Built, awaiting play: all of these, plus hunt, cake
table, lantern floating and ice fishing rules with thin scene hooks, pond menu and placing screen.

## Batch 4 detail (moved 2026-11-16)

Item 6: **Batch 4 built 2026-11-14** (hall counter second tiles, renovation decor zones, overview and valley-map refresh, wiki gift lists stay draft, M4 hosting spike text drafted in `docs/design/drafts/m4-hosting-spike-issue.md`, owner approves before filing). Left: the owner's play. Real garden pot art waits for M3d. Village trees: owner kept the layout, judge in play. #874 spouse source built with marriage; the gallery set is left. Friendship doors are built (`gates.ts`).

## Moved 2026-11-16c

6f. **Social, tools in the pack, HUD pass** (note 102, built 2026-11-16): Social roster, tools as pack stacks, 64 px slots, clock panel, bars, pack drag and trash. Left: the owner's browser and tablet check, real art (M3d), quest cancel.
6h. **Tool pass** (note 103, built 2026-11-16): scythe, grass and silo hay, water in the can with meter, hover tooltips, redrawn tool icons. Left: the owner's play, tooltip quality and price (chests, touch long press), a sim-bot rule for grass, SC-189 and SC-190.

## Moved 2026-11-16d

- (2) **#873 heart events** (note 62): 66 events (62 plus four rain events), rewards real. Left: the owner's play, seed and window edits, then 4, 8 and 10 with the voice sheets (M3d).
- (3) **#878 Secret Woods:** fully built (statue, pond fish, creatures with the Burrmouse and the Mahogany seed drop, 2026-11-14). Left: tune in play.
- (4) **Note 93 left:** species numbers to tune in play; pond art is placeholder only (built 2026-11-14).
- (5) **#876 festivals:** built 2026-11-14: Showing judging (eight groups, Stardew price bands, dishes count), rotating token counter, even-year hedge map and chest, gap signpost, booth gravestone and gourd lantern recipe, player joins the march (auto-join, owner kept). Left: multiplayer counts (M4), the owner's play, the plain walk to festival maps is built for the green and hedge (2026-11-16, note 82); other festival maps wait for their layouts.
- (6) **Batch 4 built 2026-11-14** (detail in the archive). Left: the owner's play; real garden pot art (M3d); the #874 gallery set; M4 hosting spike text in `docs/design/drafts/m4-hosting-spike-issue.md` awaits owner approval.
- (6b) **Playtest scripts** (handoff 2026-11-14i): expert day 5 and boxed-in bot fixed (bot-script problems). Left: a full pass of all three personas at `SPEED=2`, one at a time.
- (6c) **In-game menu built 2026-11-14** (note 49, 52): Pack equipment, Social, Animals, Special Items, Skills extras, journal (J), Exit saves the day. Left: the two-record save split (night record and resume record, Restart this day, title summary, export/import; note 52), paper doll. The owner checks it on a tablet.
- (6d) **In-game Guide built** (note 101): all eight categories and shop hours on a keeper's card once visited. Left: hours for shops with no keeper, the owner checks it and the tab count on a tablet.
- (6e) **Marriage (note 12) built to shell level 2026-11-14** (#934 to #939, placeholder text and art): bouquet, token, wedding, spouse room, kiss, divorce at the hall ledger, children. `npm run playtest:marriage` covers it. Left: the owner's play (nothing seen in a browser), the open owner questions in handoff 2026-11-14j, real lines and art (M3d), the ex at weddings, M4. #874 is unblocked.
- (6f) **Social roster, tools in the pack, HUD, tool pass** (notes 102, 103, built 2026-11-16, merged): left: the owner's browser and tablet check, real art (M3d), quest cancel, tooltip quality and price (chests, touch long press), a sim-bot grass rule.
- (6i) **Chests as Stardew** (note 34, built 2026-11-16): any open ground, any tool lifts or pushes, big chest swaps in, two-grid screen with colour bar, right-click one, Shift half, Add to existing stacks, Organize. Left: the owner's look (not seen in a browser), real colours and art (SC-193), greenhouse chests, a touch long-press menu.
- (6g) **Question queued (note 27):** which of Stardew's nine mobile control schemes to offer (attack aim for the mines, invisible stick, a list on Options; SC-188).
- (7) A browser look at everything built since the owner last played: hat picker, cart, herb stall, tapper, lights, rod, bombs, festival maps and activities, tailoring, pond screens and art, tea bush, woods creatures, even-year maze.

## Moved 2026-11-17b

- **Owner answers left:** none. Decided 2026-11-13: garden pot is clay 1, stone 10 and a refined crystal (smelted quartz, Stardew), taught by Alder (built: smelt recipe, letter and craft recipe); Frostfin 300g, no bundle slot; Frostday cap is Icewarden's Cap (built); the hunt prize is the emberseed (built); aged roe quality closed. Algae soup is the glassy-elver's reward (note 93).
- **Heart events** (#873, closed) and the **Secret Woods and ponds** (#878, closed) are built; real text, pond art and tuning are #950 (M3d).
- **Tablet debug app (2026-11-17).** `npm run android:apk -- --debug` and `android:install -- --debug` build "Elderglen DBG" (stage jumper, debug menu; own package id and saves), beside the normal app (docs/android.md, note 42).

## Moved from PRIORITIES.md 2026-11-18 (handoff 2026-11-18e)

Built 2026-11-17 (handoff 2026-11-17c): scheme 4 tap duration, scheme 1 auto-equip, the Diamond item with its node, Quarry and
monster sources (note 83; the shrine is built 2026-11-18), stage menu checked (all 38 stages). The hall-restored
Feast is already wired; its exit tiles wait for the drawn Hearthwell variant. The sweep script and state patch were fixed after the invitation and 8-heart failures (not rerun). The sweep (`WORKERS=3`, 11 festivals and 150 events, no findings) and `npm run sim` (62 of 100 finished by day 110) ran clean 2026-11-18 (handoff 2026-11-18d). Next: the owner's play. Run `npx vitest run --maxWorkers=4` (the default worker count segfaults here).

## Moved from PRIORITIES.md 2026-11-19b

Decided 2026-11-17: Hearthwell water stays all fishable (note 14); Import keeps the first empty slot, and the slot count should
open past five later (note 52).

Built 2026-11-17 and checks since (sweep, sim, stages): detail in `PRIORITIES_ARCHIVE.md`. Run `npx vitest run --maxWorkers=4` (the default worker count segfaults here). Next: the owner's play.

## Moved out 2026-11-20

Item 5 before the 2026-11-20 tablet play:

Item 5, **#951: play M3b end to end.** A checklist plus the stage jumper (note 42: 38 stages, `window.farmStage(name)`, `--stage` in playtests). **Directed play ran 2026-11-17** on desktop and on the tablet (agents; findings fixed in the session PR, handoff 2026-11-17). Left: the owner's own look, the Diamond rates are now read from the saved pages (SC-135 closed, note 83 decision 23, build with the shrine Diamond) and the touch checks (done on the emulator). Emulator touch checks passed 2026-11-18 (health bar, hot drink Take, gallery donation, Big Chest, stick scheme); left: finger feel (the owner's tablet). `touch.mjs` finds its tree from game state now (2026-11-19e); re-run on a device.

M4 paragraph before 2026-11-20:

M4 built headless 2026-11-18h (note 53). Two-tablet plus desktop check ran **2026-11-19f** (handoff 2026-11-19f): join by discovery and typed address, clock, read-only menus, till/plant/water, blocking with the jam pass, guest bin, host drop and the night report with beds all work by hand. Fixed on the way: lobby crash, empty packs, guest report day, duplicate names. **Next:** guest harvest and other tools, guest shop by hand, marriage flow by hand, villager lock (needs guest courtship first), file saves before release, `late-game-100` on the SM-T500. Layout page (slices 1 to 5) waits for the owner's look.

---

## Moved 2026-11-29

Designed 2026-11-24: notes 108 to 113 (#1014 to #1018). **Built 2026-11-24 (handoffs 2026-11-24b and c, headless):** #1014 guest screens (groups 1 to 5), #1015 guests off the farm (steps 1 to 4 plus the finishing pass: slayer screen, fishing bar, ice and pier, bombs), #1016 guest cabins, #1017 festivals with several players, guest copies follow the host's results (`worldfx`), note 106 step 8, Social player rows. Sim (#181): sprinklers, can refill, deterministic per seed; still no Last Seat in 168 days (note 16). **Left for the owner:** play all of it with two players (none was run in a browser), and the sim pacing options in note 16. **Build list next:** note 113 (after the M4 groups); loose ends in handoff 2026-11-25.

Built 2026-11-25 (handoff 2026-11-25, headless): #1018 year two; sim trace (note 16); per-player guest settings, wardrobe, friendship and villager marriage; furniture, chests and machines in any house; cabin move and demolish with a lost and found box. Decided: Specialty Fish 4 of 4 and the Last Seat after all 26 (Stardew); note 114 odd requests (M5). **Later session:** sim bot only (river and lake pots, Cook's and Host's letters and tea), 20-run rerun.

---

## Moved 2026-12-04 (replaced by the biggest payoff art list)

## FOCUS NOW: first glimpse (owner, 2026-12-01)

Get the version 10 art into the running game on the farm (note 119); everything else stays
placeholder, and the art items below wait. Steps 1 to 12 are built (2026-12-01 to 2026-12-03;
built log in `119_first_glimpse_built.md`): step 12 finished with the summer variant (new art
in spring and summer), hedgerow gaps, 10 edge trees back, the delta arrival ground, toolbar room
on all outdoor maps and the arch shape pass. **Next: the seasons (note 120, settled 2026-12-03)**: the owner found
summer too close to spring; a Stardew season study set the four seasons' look. Build all
four palette variants and the lawn split first (**built 2026-12-03e**: all four seasons
draw the new art; the owner's look), then the must-have pictures (bare trees,
snow caps, pond ice, hawthorn blossom, seed heads, leaf litter; **all built 2026-12-03f**,
note 120 packages 4 to 12; 2026-12-03f). The owner's look 2026-12-03: spring, summer and fall good, winter needed work;
**winter pass built 2026-12-03g and 2026-12-03h**; the art pass 2 build list (note 120)
has items 1 to 6 and 8 built (handoff 2026-12-03h). Owner's look 2026-12-04: fall good, winter
still fake; **snow redo** (note 120, rulings 1 to 9: snow close to Stardew) packages 31 to 34
built 2026-12-04 (colour, drifts, shadows, grass); owner: "much better". 35 and 35b (bold bare
oak and birch, shape pass) and 33b (one translucent shadow in all seasons) built 2026-12-04b.
**Next:** young oak and birch in the bold style (plus shape pass), 36 conifer snow, 37
footprints, 38 small details; then bracken, summer and spring flowers, spring leaf tips. Every
generated picture now gets a shape pass (`docs/agent-workflow.md`). Other step 12 follow-ups are
in handoff 2026-12-03c. The sim money check (old farm
map side by side, note 98) and the 84 day playtest table are still to write up.

## Art (owner, 2026-11-29; waits for the first glimpse)

The owner picks the art up next, ahead of the M3b list. Workflow locked 2026-11-30 (ADR 0018,
`art-source/README.md`); note 115 (sprite sheet pipeline) settled; ground tiles in note 116.
**Art direction set 2026-11-30** (note 117, ADR 0019): an old world pastoral in the spirit of
The Lord of the Rings, land muted and life saturated, a palette per region as palette
variants. **Version 10 rounds built 2026-11-30** (handoff 2026-11-30c): cottage, wall and
hedgerow, landmark oak, arch, grass, four growable trees, with shape passes on all but
the arch (birch shape pass 2026-11-30d). **Next:** the arch shape pass, the owner's look at the v10 targets (now with the Scots pine
and yew), then the note 115 build order. Growth stages for the four ring 1 trees built
2026-12-02 (note 119 step 12.9).
**Tree set settled 2026-11-30** (note 118): ring 1 is oak, birch, Scots pine, yew; beech and
ash wait for ring 2. Scots pine and yew grown stages built 2026-12-01 (structure and shape
passes, the `needle` ramp; handoff 2026-12-01).

## Moved 2026-12-04 (M3b built-and-waiting paragraphs, condensed in PRIORITIES.md)

Decided 2026-11-18: shrine score 21, Diamond sources (floor 120 drop, Crystalarium copies, ponds, no fishing chest), Feast caps 300 and 100; multiplayer rulings for shrine, gallery, orders and player marriage are in note 53; note 12 now has the two-player wedding and divorce steps (drafted 2026-11-18, owner decided: the wedding plays after night 3 with no wait for the partner, the proposer's cabin is home, the filer pays the fee, divorce at the hall ledger (30,5)). Build with M4.

M4 built headless 2026-11-18h (note 53). Two-tablet plus desktop check ran 2026-11-19f. Guest intents built: till, plant, water, bin, harvest, axe, pickaxe (2026-11-20). Marriage ran 2026-11-21: the spouse walks out, the token needs house tier 1; #991 wedding scene has no movement, #992 beds. **Built 2026-11-21k:** player rows on Social; steps 3 to 5 and #976 were already built (issues stale). **Next:** guest animals, guest shop by hand, spouse life, divorce and children by hand, villager lock (needs guest courtship), guest pile pickup and camp chest, player rows on top of Social, file saves before release. Layout page (slices 1 to 5) waits for the owner's look.

Audio built 2026-11-21 (note 107, ADR 0017; handoff 2026-11-21g): effects, ambience, 18 music slots (6 synth placeholders), Options sliders. **Left: the owner listens** (`/audio.html` or the tablet), swaps tracks, tunes sounds.

Built 2026-11-23 (handoff 2026-11-23, one PR): energy rules (note 07), level 10 professions for foraging, mining and combat, the Hearthsilver grade (crops, forage, fish, animal goods, casks), per-person beds with Maren's room and Marl's tent (#992), #1002 proof moves, the slayer wall list and reward shop at Maren's, rare gilded creatures and dangerous mode. All left for the owner's play; the lever timing was ruled 2026-11-24 (next day, note 109).

Built 2026-11-21 (handoff 2026-11-21j): #991 wedding movement (player wedding only), #992 bed marks (nothing draws them yet), #977 injectable RNG in core. Left for the owner's look and play.

Alongside: the wiki (#910, note 100; built for every category, every item has a picture; text cleared for crops, fish, forage, items, places and rooms; draft text left for bundles, recipes, people and five gem names; left: owner reads the draft text and clears flags, gift lists (`giftsDraft`), people prose with the voice sheets, hosting after M3d), Stardew checks rows (open: SC-188 only; the rest answered or closed as ours, on purpose, 2026-11-17). M4 hosting spike filed as #948.

M4 built headless 2026-11-24 and 2026-11-25 (#1014 to #1018, detail in `PRIORITIES_ARCHIVE.md`); left the owner's two-player play and note 113 (#1024). Sim (#181) rerun 2026-11-29: Trap Catch works, the hall never finishes (note 16).

2026-11-29 (handoff 2026-11-29): #876 festival rulings built and all six in-place festivals passed by hand. **Parked build list** (not started): guest `worldfx` drift (quests, achievements, guide, wallet); guest letters beyond the Feast letter; a guest's villager spouse in the cabin (spouse room, children, divorce chest, other players at the wedding); M4 leftovers (guest animals, guest pile pickup, camp chest, villager lock); small fixes (pier gate tile, chest colour repaint, the pearl with one free slot). The spouse and M4 items stop on design gaps.

## Item 2b built detail (moved 2026-12-05m)

2b. **New game screen** (owner, 2026-12-04, like Stardew's character creator): name, farm
    name, a favourite thing, the player's look (skin, hair, shirt, trousers, accessory, colour
    sliders, a random button), pet choice and the farm type (today's `farm-choice` screen)
    on one screen with a live preview. **Design drafted 2026-12-04:** note 121 (five peoples,
    female and male, own heights, a large set of look parts) and note 122 (pet: cat, dog,
    fox, beaver). Open items settled (rulings 10 to 18: mirror, skin tone lists, 30 hairstyles
    and 16 accessories kept, 150 people lines, cell 16 by 36, five fits). **Built
    2026-12-04f:** the ten bodies walk in all directions (owner: look good) and the game draws
    them at 16 by 36. **Built 2026-12-04h:** the creator screen (look saved in the save,
    `?body=` now a test override), the pet (rulings 4 to 7, rules, art with a shape pass,
    Dilly's arrival, bowl, petting, gifts). **Built 2026-12-05:** all 30 hairstyles on the
    ten bodies, shape passed (owner: look great). **Eye layer and face items seeded 2026-12-05f**
    (A1). **Face items shape pass (A1b) and facial hair (A2, A2b) built 2026-12-05m.** Left, in
    order: garments (part list to design first), the creator pickers,
    mirror and guest variant, the lines package (ruling 13),
    creator follow-ups, the owner's look at the creator and the pets.

## Screen polish item 0 detail (moved 2026-12-06)

   **Steps 1 to 5 and the whole number default zoom built 2026-12-05i and j**, approved
   as is by the owner 2026-12-05 (3x default zoom kept). **Step 6 built 2026-12-05k:** the
   bigger cottage with a roof storey on the farm, fuller birch and pine crowns, trees in
   clumps with shared shade pools; crowns, clumps and cottage approved 2026-12-05. **The
   cottage grows up (owner): built 2026-12-05l**, a ground floor cottage at tiers 0 and 1, the
   two storey one from tier 2, with tier overlays. **Key frame 1 redone 2026-12-05m** (the
   game frame now meets it; litter kept to edges, K3a). Left: the owner's look at the tiers
   (handoff 2026-12-05l) and the key frame 1 lights question (handoff 2026-12-05m).
   **Later (owner, 2026-12-06):** make the wood margin around the farm narrower: today it
   reads about 5 trees deep, 2 or 3 is enough (the margin and edge woods, note 125 K6).

## Item icons built detail (moved 2026-12-07d)

Tools (51), forage (39) and fish (52) built and shape passed 2026-12-05m (note 115, I1 to I4b);
materials (24), artisan goods (43) and dishes (30) 2026-12-07b (I5 to I7b); polish round (IP1 to
IP4), the old pictures inside drawn sheets (forage goods, fish goods and shellfish, 124 roe) and
minerals (69) 2026-12-07c (I8 to I11b). Tools redrawn by the new rules 2026-12-07d (RT1 to RT5).

## Moved 2026-12-08c

Item 6 icon history: drawing (detail in the archive and note 115). **Tools (51) redrawn as solid, lit items 2026-12-07d** (RT1 to RT5; Hearthsilver now `azure` everywhere). **Materials (24), forage goods (7) and crop harvest icons (27) redrawn 2026-12-07e** (IR1, IR2 with fix passes). **Forage pickups (39), fish (52, shared fish kit), fish goods (18) and roe redrawn 2026-12-08** (IR3 to IR6 with fix passes). **Artisan (43, IR7), dishes (30, IR8) and minerals (69, IR9a and IR9b) redrawn 2026-12-08b.**

## FOCUS NOW items moved 2026-12-11

Item 0: **Screen polish first (note 125, owner 2026-12-05):** the gap to Stardew is the whole
   screen (value range, ground shapes, shadows, detail), not single pieces. Colour version 3
   (earthy, rich shade), key frame 1 (farm yard) approved. Build order in note 125: colour
   ramps, ground shapes, shadows, woods floor, detail clumps, tree masses; then the whole
   number default zoom. Every place's build starts from an approved key frame.
   Steps 1 to 6, the cottage tiers and key frame 1 built 2026-12-05i to m (detail in the
   archive); **tiers and key frame 1 lights approved 2026-12-06** (CH1 chimney fix built).
   **Farm wood margin 2 to 3 trees deep: built and approved 2026-12-07 (K6b).**

Item 1: **Sheet pipeline: built 2026-12-04** (#1055, handoff 2026-12-04d): 963 keys seeded into
   20 sheets under `art/`, their painters deleted. Next pipeline step is the land (note 115
   step 3) when the map art comes up.

Item 2: **The player on the note 15 body: built 2026-12-04** (#1056): layered 16 by 32 sheets in
   `art/people/`, four facings, walk, hat on the body. Owner approved the look 2026-12-04;
   the walk was loosened (package 2c) and a diagonal walk shows the side view. **Villagers on
   the shared bodies built 2026-12-05b** (rulings 19, 20: child bodies, colours until garments);
   left the owner's look and edits to `src/content/villager-looks.json`.

Item 3: **Crops: built 2026-12-05d** (note 123): all 27 crops' stages, icons and seed packets in
   the new art, shape passed; the generic sets retired. Left the owner's look.

Item 4: **UI: built 2026-12-05f** (note 124, handoff 2026-12-05f): oak, vellum and knotwork kit on
   every screen, HUD, dialogue box with initial and portrait. Owner's first comments built
   2026-12-05g (top right in Stardew's layout, contrast, can meter, tooltip, look at start,
   stump, fade). **P1b (top right shape pass, season icons) and D1 (more lines in the box,
   the dialogue key from the bindings) built 2026-12-05m.** Left: the owner's look.

Item 6: **Item icons by the new drawing rules (note 115, owner 2026-12-07).** All sheets have a first
   drawing; **every icon sheet, wear, rocks and small placed things redrawn by the rules
   2026-12-07d to 2026-12-08d** (IR1 to IR15a; detail in note 115 and the archive).
   Tall machines (16 by 32): **all 17 done 2026-12-09**, finished stills and working loops in
   the game (keg c14 key, batches 1 to 4, note 115). Not yet watched in the running game.
   Decor (25 standing, 2026-12-10): shapes approved (ID1), own sheets by size (ID2), batch 1 fire
   pieces finished with flicker loops in the game (ID3, ID4). **Batches 2 to 4 done and approved
   2026-12-10** (ID5 to ID8g): lamp posts, rod, gourd; upright chests with paint layers and a
   lid swing; gravestone, hay bale, two lanterns; candle flames in all lamps, lanterns as night
   lights. **Batch 5 done and approved 2026-12-11** (ID9, ID9b): bird house, doghouses, cat
   trees; all 25 standing decor finished. Next: plants (23), creatures (16), ponds (2); furniture
   (68) needs a design talk.

Item 6 and 8 detail moved 2026-12-12h: plants (all six fruit trees approved 2026-12-11c, with
`-summer` siblings for peach, pomegranate and orange; own bare winter trees FT7f to FT12, orange
bare too; tea bush four stages TB1, one look all year; TS1 own sheets, season siblings, single
fruits on the crown, wild trees' shadow). Young stages YT1 to YT7c own per species, one look all
year, in game as YT8 with the summer palette every season. Night lights (note 129) left list
before 2026-12-12h: mine darkness look (`MINE_DEPTH`), colour tuning, guests lighting fires.

## Moved 2026-12-13c: item 6 built detail

Item 6: **Item icons by the new drawing rules (note 115).** Every icon sheet, wear, rocks, small placed
   things and all 17 tall machines done 2026-12-07 to 09; all 25 standing decor finished and
   approved 2026-12-10 to 11 (ID1 to ID9b). **Plants** (note 115, "Plants round"): all six fruit
   trees approved 2026-12-11c; own bare winter trees and the tea bush approved 2026-12-12; **all in game 2026-12-12b** (TS1). **Young stages (2026-12-12c, d):** all six in game (YT8). Left: the owner's look at the in-game young trees; fruit tree sway. Then creatures (16), ponds (2); **furniture (note 130):** system F1 to F5 built 2026-12-12f; **F6 core sets (55 placeholder pieces), five catalogues and Oriel's start set built 2026-12-12h.** **Art 2026-12-12i, j:** all five sets drawn and in game; human, Brimmer, dwarf and wizard shape passed. **2026-12-12k, 2026-12-13:** reviewer and hand draw rounds done for all five sets; Brimmer turned bed redrawn; square pieces stay one way (ruling 2 amended, F7). **All five sets approved by the owner 2026-12-13**; leftovers done (fern left). **Sellers (note 132):** S1 stocks and S2 corners built 2026-12-13b; ruling 5 (2026-12-13c): corners sell their own core set, the 15 fixed pieces dropped (S1b built); the stands (S3) are drawn inside the interiors pass (item 5b).

## Moved 2026-12-14b

- Item 5b farm house detail: I0 to I1e (walls, key frame, the set in game) built 2026-12-13 to 13e. Note 134 (bed piece is the sleep spot) built 2026-12-13f. Note 135 (I2) settled 2026-12-13g; I2a to I2c approved 2026-12-13h, I2d coverings (20, two a people) built and approved, I2e stone cellar (one slot doors both ways) and I2f 33 casks built 2026-12-13h; the cellar approved in game 2026-12-14.

- 2026-12-14d: note 136 H1 to H5 built (household furniture placed in eight Brimmer maps, 14 new pieces, shape pass, independent review, hand draw round); the owner found the burrow plans too alike, so 2026-12-14e re-planned all eight houses.

## Moved 2026-12-15d: item 5b Brimmer house detail

**Owner 2026-12-14e: a plan of its own per Brimmer house** (note 136 addendum); P1 plans approved, P2a to P2d (all eight maps in game, shop rooms kept) built; P3 furnishing: 21 signature pieces seeded, shape passed and placed in all eight houses (P3a to P3d, 2026-12-14f); P3e and P3e2 independent reviews and placement fixes done 2026-12-14g; P3f1 to P3f4 (flipped east seats, warm soot, settle for two, 5 wide bench, a 3 by 2 table per house, rag runner) built and placed 2026-12-15, P3f5a review and P3f5b and c hand marks on all 27 pieces done, the eight houses approved by the owner 2026-12-15b; windows (note 136 W1 to W4: three kinds, day pools, hung piece checker, table lamps in the small bedrooms) built 2026-12-15c;

## Moved 2026-12-17d: item 5b interiors detail

5b. **Interiors next (owner, 2026-12-13c), in this order:** (1) the farm house inside: the
    shell art (cob walls, beams, flagstone floor, hearth; note 41 ruling 3, note 85 plan) and how
    wallpaper and flooring sit on it; (2) the village interiors on the shared shells (note 58),
    by people style, from the checked layouts (note 86); (3) the furniture stands drawn as part of
    each shop's interior. Note 133 (2026-12-13): 3 row top walls, wallpaper covers the whole
    wall, warm near-black outside. Farm house done (notes 133 to 135). Village interiors: note 136, V0 to V3 and H1 to H5 built and approved 2026-12-14b to d (detail in the note and `PRIORITIES_ARCHIVE.md`). Brimmer houses built and approved 2026-12-14e to 15d (archive); left the owner's look in the houses. **V4 healer (elf) and V5 library (dwarf):** in game 2026-12-15f; left the owner's look in game (`v4e-healer-game.png`, `v5e-library-game.png`). **L1 built-in lamp light:** built 2026-12-15e. **V6 kingdom stone (2026-12-16):** Outpost post room and steward's rooms key frames approved, both in game 2026-12-16b (V6k1 to V6m); left the owner's look in game (`v6k2-outpost-game.png`, `v6l-steward-game.png`); **Hall (2026-12-16d):** T plan map built (V6o1); restored (V6q) and ruined (V6r) key frames approved; **in game 2026-12-17 (V6s1 to V6s3):** baked region pictures per room state, collision per state, wash and plaque marks; owner's look passed 2026-12-17c. Wall top corner holes fixed and farm house windows built in (note 135 addendum) 2026-12-17c; left the owner's look at the windows.

## Moved 2026-12-20f

- Item 5c detail: **F6 built 2026-12-18c** (note 137); left the owner's look in game. **5c (2), other outsides (note 138):** O0 to O2 approved 2026-12-19; O3 fisher's hut approved 2026-12-19b (burrow from the hatter's mound code); farmstead approved 2026-12-19c, its yard on the map; O4 elf house and hermit's tower approved 2026-12-19d; O5 quarry tent approved 2026-12-19e (3 by 3 lot, door (11, 9)); O6 built 2026-12-19e (pictures in game, door overlays and props for the outlying four, farmstead fence, quarry camp moved), approved 2026-12-19e. **Shop doors (note 139, settled 2026-12-19):** D2 rules built (outlying four lock, open door walked through); D3 door overlays and props go with each building's art. Creatures and ponds (item 6) after 5c.
- Item 6b detail: 6b. **Farm animal pass (owner, 2026-12-19; rulings in note 140, 2026-12-19f, gate replaces Let out; A2 coop art approved 2026-12-19f; A3 barn art approved 2026-12-20; A1 gate rules built 2026-12-20b; A4 hook-up built 2026-12-20c; A5 farmstead cows built and approved 2026-12-20d):** left the owner's look at the farm herd in game.
    Random walk check (case f) fixed 2026-12-20e: the 1 s push limit spans creatures; the check no longer counts solid corners or a let-through player following an animal.

## Moved 2026-12-29: the old priority list, as it stood

Replaced by two short lists (build work, the owner's looks and play). Nearly all of it was built.

### NOW WITH THE OWNER: play comments, round two (note 150, 2026-12-28)

All 25 comments built or answered. Left: the owner's play (handoff 2026-12-28b), then note 148's open rows.

### NOW WITH THE OWNER: the wild areas' art (note 147, 2026-12-26)

Every outdoor map is finished (#1196 to #1206). Left: the owner's look (`archive/2026-12-26.md`), then R7's leftovers.

### NOW WITH THE OWNER: play comments (note 146, 2026-12-25)

All 38 comments from sections 1 and 2 of `docs/play-checklist.md` are answered or built (#1189 to #1191 and round four).
Left: the owner's look (tree sway, sounds, shrine, map, tablet), then sections 3 on. The full playtest run (note 143, F3) waits.

### FOCUS NOW: biggest payoff art (owner, 2026-12-04)

The owner, 2026-12-04: the season polish went too far into the weeds. Next sessions are
**builds only, biggest payoff first**, top to bottom.

0. **Screen polish (note 125):** steps 1 to 6, cottage tiers, key frame 1 and the farm wood
   margin built and approved 2026-12-05 to 07. Every place's build starts from an approved key frame.
1. **Sheet pipeline: built 2026-12-04** (#1055). Next step: the land (note 115 step 3) with the map art.
2. **Player and villagers on the note 15 bodies: built 2026-12-04 and 05b** (#1056). Left the
   owner's look and edits to `src/content/villager-looks.json`.
2b. **New game screen** (notes 121, 122): built 2026-12-04 to 05m (detail in the archive). Left:
    garments, creator pickers, mirror and guest variant, lines package, the owner's look.
3. **Crops: built 2026-12-05d** (note 123). Left the owner's look.
4. **UI: built 2026-12-05f to m** (note 124). Left the owner's look.
5. **The village map in the new art.** Pictures in game, ground, roads as the mock, winter
   track and meandering rivers built and approved 2026-12-07 (notes 127, 128; handoff
   2026-12-07). **RV6 bank wiggle, walkers' nearer Mountain exit (W1) and the hall wing fade
   (F1) built 2026-12-07b.** **Farm home settled 2026-12-12:** the cottage as Oriel's house,
   two floors on one map (note 85), inside follows the outside (note 41 rulings); its
   interior art waits for the furniture talk.
5b. **Interiors (owner, 2026-12-13c):** the farm house (notes 133 to 135) and all twelve Hearthwell
    interiors plus the hall (note 136, V0 to V6) built and approved; house windows built in and
    approved 2026-12-17c. Left the owner's looks in game (Brimmer houses, healer, library, Outpost,
    steward). Detail in `PRIORITIES_ARCHIVE.md`.
5c. **The other buildings (owner, 2026-12-17d), outsides first, interiors later.** (1) farm
    buildings (note 137, F6 built); (2) the other seven outsides (note 138, O2 to O6 approved); (3)
    **the interiors (note 142): all drawn and reviewed 2026-12-22; left the owner's looks (list in note 143).**
6. **Item icons by the new drawing rules (note 115).** Icons, machines, decor, fruit trees,
   young stages and all five furniture sets done and approved by 2026-12-13 (detail in
   `PRIORITIES_ARCHIVE.md`). Tree sway redone 2026-12-25 (#1183, owner to judge). Left: the owner's look at the in-game young trees;
   **creatures in game 2026-12-21** (note 141 C5: sheets, poses, shadows; look and motion approved by the owner); ferns done and approved. **Next: ponds (2)**, which need the owner's Stardew fish pond screenshots (empty, stocked, beside the farmer). **Sellers (note 132):** S1, S2 and
   S1b built (corners sell their own core set, ruling 5); the stands (S3) are drawn in item 5b.
6b. **Farm animal pass (note 140):** A1 to A5 built 2026-12-19f to 20d (coop, barn and cows approved); random walk check fixed 2026-12-20e. Left the owner's look at the farm herd in game.
7. **Map change speed (note 128):** built 2026-12-07; garbage collection measured 2026-12-21, 4 percent at
   most, nothing to do.
8. **Night lights built 2026-12-12 and 12h** (notes 129 and 131).  Farm at night approved 2026-12-21. Left: indoor look with the cottage art, window and lamp night pictures, castle sub-band light.
Owner's looks waiting: night indoors, rain, mines. Season polish parked in `PRIORITIES_LATER.md`.

### NOW: finish M3b (agreed 2026-11-12)

The exit test is "bundles 1 to 26 can be filled". Work this list top to bottom; the first
open item is the next task. Issues are in the M3b GitHub milestone. Update this list in
every handoff pull request. Do not start items from the sections below until it is done,
unless the owner says so.

Decided 2026-11-12: the Last Seat opens after ALL other bundles (built). #876 and #879 are closed. Guests' Board +500 friendship (built), up to five heart events a person.

Open, top to bottom:

1. **Festivals** (notes 82, 105): all built, #876 closed 2026-12-29. Left: the owner's play (#951); multiplayer counts are M4.
2. **Save split** (note 52, built 2026-11-16; desktop browser check 2026-11-18 passed, `playtest/save.mjs`, takeover race fixed): emulator check 2026-11-18 (handoff 2026-11-18e): debug menu and Pack tab worn slots work by touch; `persist()` returns false on the emulator WebView (real tablet unknown). Tablets 2026-11-19: `persist()` false on both. Left: the owner's look.
3. **Gallery** (note 104, 94 items after High gem B was removed 2026-11-18; the museum order is built): left the owner's look, display case, librarian lines (M3d). The 60-donation key opens a new hidden area, its own note, M3d or later.
4. **Built to shell level 2026-11-16, left the owner's look:** control schemes (note 27; 1, 4 and 9 are real, SC-188), marriage (note 12; SC-201 to 203), chests and tools (notes 34, 49, 101 to 103), sim (55 of 100 finished by day 112, no drift).
5. **#951: play M3b end to end** (live checklist `docs/handoffs/PLAYCHECKS.md`, run with `/playcheck <area>`; stage jumper, note 42). Done headless 2026-11-21: Marriage, Festivals, Mines and combat, Fishing, Bundles (30 of 30), Places and other systems (handoff 2026-11-21f), Heart events (150 of 150 on the real-map build, 2026-11-22, under the sweep cap; step 5 journal replay built, #1003 closed 2026-12-04; #1002 proof moves built 2026-11-23). Saves and device passed on the SM-T500 and the spouse-at-night probe passed (handoff 2026-11-21i). Farm ponds by hand passed 2026-11-22 (patch keys and stages `farm-pond-product`, `farm-pond-quest`). Tablet checks are text first (`scripts/playtest/probe.mjs`).

**Built, waiting on the owner's play or look** (detail moved to `PRIORITIES_ARCHIVE.md`
2026-12-04): M4 two-player play (notes 53, 108 to 112), marriage and the wedding (#991 built, #992
beds), audio (note 107: listen at `/audio.html`, swap tracks), the 2026-11-23 build
(energy, level 10 professions, Hearthsilver, beds, slayer shop, gilded creatures), the
layout page (slices 1 to 5). Open alongside: the wiki text (#910, note 100), SC-188.
Decisions from 2026-11-18 (shrine, Diamonds, Feast caps, two-player wedding) are in notes
12, 53 and the archive. The parked M4 and spouse build list is in `PRIORITIES_LATER.md`.

### Milestone order (ADR 0020)

M3 and M3b (close out: the owner's play), M3c story and ending (built, note 143), M4
multiplayer, M3d polish, then M5 and M6. Map areas (notes 71 to 78) are M3b.

### After M3b

Other open items, the layout and tiles track (note 81) and leftovers are in
`PRIORITIES_LATER.md` (not read at start).

## Moved 2026-12-29: the layout and tiles track, as it stood

Rules: `docs/design/81_layout_shared_rules.md`. Art waits for M3d.

Done, owner checked (2026-11-11): step 1 farm (note 55, #776), step 2 festival spots
(note 82), step 3 heart events and spouses (note 84, #600), step 4 interior plans
(note 86), step 11 farmhouse and cabin drafts (note 85, build issues next).

- Step 5: Layout page design note (note 87), slices 1 to 5 built (#970, #971, #984 to #986). Next: your look at `/layout.html` (`npm run dev`).
- Step 6 (owner): Hands-on play of the built areas to check placeholder metrics (paths
  2 wide, doors 1, 60 s on foot and 30 s on the horse to cross).
- Step 7: Layout page built (see step 5); one pair gap listed in `KNOWN_PAIR_GAPS` (`secret-woods` exit `to_forest`).
- Step 8: M4 spike desktop part done 2026-11-18 (note 53): the 120 by 120 cap stays (host holds all 38 maps in about 69 MB). Tablet runs done 2026-11-19; left: the jam rule with people walking, battery drain.
- Step 9: Valley maps, area by area (note 71 order), after step 6.
- Step 10: Festival layouts, from step 2.
- Step 12: Mines (the combat leftovers, #598, are closed).
- Steps 13 to 16 (M3d): `above` layer and seasonal tilesets, reference images and
  style sheet, licence ADR for generated art, the art swap.
- The other interiors are built (note 86, #853 to #860) from the checked drafts (doors 1 tile, 2026-11-12), with the
  shared test `tests/interior-reach.test.ts` and the converter
  `scripts/interiors/tmj-to-map.mjs`. Left: the owner's call on the `AISLE_EXCEPTIONS` lists, game code that reads
  `gate` (friendship doors), spouse route code (note 84), the cabin (M4).

## Finished 2026-12-29

- **Tool pictures per grade** (#1194): the smithy, forge, debug menu and dragged icons show a tool at its grade, as the toolbar
  already did.
- **Berry bushes** (note 152): the bushes of the village and the wild maps fill with berries, spring 15 to 18 and fall 8 to 11.
- **Android app: Save to file** (#1192): opens Android's save sheet; saving, overwriting and loading back checked on an emulated
  tablet, Android 16. Google Drive was not tried.
- **Winter nights and drifts** (note 147, R7): the track can be followed at night, and the drifts lost their blue outline.
- **Fish pond art** (#950, note 93): stone rim with reeds, four seasons, the pit, seven water colours, drifting fish.
- **One shop screen** (note 153): the store's layout, a portrait and a greeting at every counter.
- **Portraits** (note 15, #1220): all 30 people, seen and approved by the owner on 2026-12-29. The owner's pencil drawings
  replace them as they come (sheets: `art-source/build/portrait-sheets/`).
- **The last furniture art** (note 154): the workbench, five catalogs, 13 festival pieces and 7 ornaments have pictures, sizes
  and uses. The list had said 56 pieces; 30 of them, the villager tokens, already had pictures (#1188).
- **The playtest run** (note 143, F3): the smaller version, chosen by the owner. All 311 festival and heart event runs and 20
  system checks; one small fault in the hall page, fixed. The festival gates are walked through on their day.

## Moved 2026-12-30c: seen in play by the owner

- **The lantern box** (note 157, #1226): The Lamplighter at the box in the inn.
- **The mirror** at home (note 158, #1226) and the play comment fixes in handoff `2026-12-30b.md`.
- **The ring 1 changes** (notes 155 and 156, #1224 and #1225): travel charms, effect badges, professions, names and the hall
  keepsakes.
- **Berry bushes** (note 152) and the **tool pictures** (#1194): approved in play.
- **The fish pond** (#950, note 93): the art, and its screen with icons in place of text, approved. Its numbers are still to tune.
- **Shopkeepers** (note 153): every named keeper's portrait shows from the first visit, approved.
- **The winter road and drifts** (note 147, R7): approved; the boot prints painted on the road are taken out.
- **Footprints that fade** (note 159): built and approved in play, 2026-12-30.
- **The carpenter's building work** (notes 60 and 160, #1227): building pictures, the house upgrade's words, the silo placed where
  you like, and placing on the real farm. Approved in play, 2026-12-30.
- **Rooms and scenes seen in game** (notes 129, 136, 140, 142): Brimmer houses, healer, library, Outpost, steward, the other
  interiors, the farm herd, young fruit trees, and night light in rain and in the mines. All approved, 2026-12-31. The rain's
  colour is fine, but rain must be seen falling: note 161.
- **Fruit trees fade** with their fruit and shadow when you walk behind them. Approved in play, 2026-12-31.
- **Falling rain** (note 161): streaks, splashes, storms and rain at night. Approved in play, 2026-12-31. Its speed on the tablets
  is not measured yet.
- **The wild areas' art** (note 147): Forest, Mountain, delta, quarry and cove approved in play, 2026-12-31.
- **Falling snow** (note 162): approved 2026-12-31 ("snow looks great now!"), after 40 percent more flakes at the owner's wish. Speed on the tablets not measured yet.
- **Tool swing** (note 150): left and right, then the hoe's, axe's and pickaxe's own views facing up and down. All approved in play, 2026-12-31.
  The watering can gets the same treatment.
- **Tree shade goes with the tree** (note 164) and **the watering can facing down** (note 150): approved 2026-12-31. Cuthbert's event in rain, with everyone equally bright: approved 2026-12-31.
- **Tree sway on the farm** (note 163), its movement and how often it happens in each weather: approved 2026-12-31.
- **The fisher's hut in the lake** (note 138, last section): approved 2026-12-31, kept as is. The owner's one thought: a halfling mound in a lake is a
  little odd, but okay.
- **Outdoor heart events at night** (note 129): approved 2026-12-31.
- **Tools facing up** (note 150): watering can, hoe, axe and pickaxe straight on the middle line. Approved 2026-12-31.
- **Windy days in spring and fall** (note 166): the look approved 2026-12-31. Open: petals in summer and the wind's sound (`PRIORITIES.md`).
- **Tree sway in the wild areas** (note 163): approved in play, 2026-12-31.
- **Windy days by ear, and footsteps** (note 166, note 150 comment 13): both louder, and no petals on a summer windy day. Approved in play,
  2027-01-01.
- **Visual screens, first part** (note 167): the Journal, coop, barn, animal card, hat picking, collections, skills, and rings and boots
  approved in play, 2027-01-01. Comments built the same day: hay one at a time with the whole bench to fill, the hat on the head in the
  Pack, the Shelf in front, effect words on rings and boots, a new Farming icon.

## Done 2027-01-01 (second session)

- Hats and clothes as backpack items with a dresser (note 169), the art of all shirts, trousers, four skirts and the first four hats
  (note 170), used lures kept (note 168), and the two playtest failures (`ways`, `new-player-3s`: both scripts were out of date).
- From the later list: the travel cart at the inn and on both farms, and the Animal Catalog's picture.

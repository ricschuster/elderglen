# Manual playtest scripts

Scripted playthroughs of the game in headless Chromium. They are run by hand
only. They are not part of `npm run check` or CI, and nothing here is a test
that gates a merge.

A script plays with key presses (plus one mouse click on the end screen) and
reads the live game state after each action to check the result. It reports
findings (a wrong price, a failed hand-in, bad crop growth) and any console
errors. The game's weather and forage are random, so reruns differ.

## Run

1. Once per Playwright version: `npx playwright install chromium`.
2. Start the dev server: `npm run dev`. The scripts need the dev build, because
   they use `window.farmDebug`.
3. In another terminal: `npm run playtest -- expert` (or `intermediate`, or
   `casual`). A full run takes 10 to 20 minutes.
4. `npm run playtest:late` leaves a new game standing until 2 am and checks the
   pass-out. It takes about 14 minutes.

5. `npm run playtest:tap` taps a tile, a tree and an unreachable spot in the
   tap-to-move scheme (about 15 seconds).
6. `npm run playtest:touch` plays one short loop with touch events only, in a
   tablet-sized touch browser (1200x700 CSS pixels, like the SM-T500): the
   stick, the toolbar, till, plant, water and harvest (with Action), a second finger on Use
   while the stick is held, hold Use to chop a tree and its stump, ground goods picked up by walking, the
   shop (in Hearthwell's general store), the hall, the bed in the house, the report and Continue on the title
   screen. It also checks touch target sizes. About 85 seconds.

7. `npm run playtest:controls` checks the input profiles (note 45): a mouse drag
   does not move the player on desktop, the keyboard does not on touch, and a
   rebound key works. About 20 seconds.

   `npm run playtest:mouse` checks the desktop mouse (note 46): a near click uses
   the cursor tile, a far click turns and uses the adjacent tile, a toolbar click
   selects and uses nothing, right-click shows no browser menu, the wheel changes
   the slot and the page does not scroll, and holding the left button with the
   axe keeps chopping. About 15 seconds.

8. `node scripts/playtest/bin.mjs` ships, takes back, ships part through the
   prompt, sleeps, and checks the payout, summary and report. About 10 seconds.
   `node scripts/playtest/save.mjs` checks the save split in the browser (note 52): the night and resume
   records, Continue and Restart this day, Export and Import (and three bad files), the two-tab guard and a late
   stage's size. About 50 seconds.

9. `node scripts/playtest/wood.mjs` plays a chopper: it fells the starting trees
   with a held key, sleeps when the energy is low, and reports the days, energy
   and wood to reach 450 wood (`WOOD_TARGET` changes it). About 3 minutes.

10. `node scripts/playtest/sleep-edges.mjs` checks the edges of a night in bed (note 134): 2:00 striking while the
    light goes, Action in the fade, the morning the house is finished, the menu on waking and a wedding on such a
    morning. `CASES=1,3` runs some of them. About two minutes.

11. `npm run sim -- <expert|intermediate|casual> [runs] [maxDay]` is not a browser
   run. It plays the rules in `src/core/` headless (`docs/design/98_headless_playtest.md`),
   charges game minutes for walking and key presses, and prints the days to each
   hall bundle over many seeds (the bot does not play Woodland, Artisan Goods or
   the Smith's, and "all played bundles" leaves them out) (default 100 runs to day 84). Runs are exactly
   repeatable: the seed is the run number. It needs no dev server and takes
   about 30 s a run to day 84 (2026-12-04), so 100 runs take most of an hour: pass fewer runs, or run the personas side by side. The time model is in `scripts/sim/world.ts` (`TIME`). Compare
   two builds by running the same personas on both.

`node scripts/playtest/lore.mjs` digs up a library page, rereads it at the shelf and reads four carved stones (note 144).
`node scripts/playtest/menu-fit.mjs` opens every tab of the menu and every list screen at three desktop sizes and one
tablet size, scrolls each list to its end, and fails when texts, rows or buttons overlap or leave the frame. `ONLY=hats` runs
the screens with that in their name.
What the fresh players of note 148 stumbled on is kept by short scripts, each under a minute or so: `new-player-3s.mjs` (the way
down in the mine, a full backpack, the rod from a few tiles off), `mine-dig.mjs`, `way-parts.mjs`, `ways.mjs`, `cast.mjs`, `dark.mjs`
and `resume.mjs`.
`SAVE_FILE=<file> node scripts/playtest/tap-sweep.mjs` loads a saved farm by touch and taps every person, counter, sign and way out
on every map, and checks the way words and the goal box (about 6 minutes). `MAPS=farm,store` and `THINGS=<regex>` cut it down.
A few findings are the script's own: a scene that starts on arrival, or a tap that hits the debug button.
`SAVE_FILE=<file> node scripts/playtest/finish.mjs` loads a save that `npm run sim:finish` wrote on the day its Last Seat
was done (`SIM_SAVE=<file>`) and plays the ending from it (note 143 F1). It needs that file, so `all.mjs` leaves it out.
`node scripts/playtest/all.mjs [name ...]` runs every playtest that can pass or fail, one after the other, and prints a
summary (the ring 1 proof, note 143 block F). It takes hours; name some to run only those.

`npm run playtest:bundles` checks the M3b exit test "every hall bundle can be filled" in the real UI
(about 80 seconds, `SPEED=4`): it gives the exact goods with `farmGive`, walks to each room's scroll in the
hall, hands every good in on the hall screen with the keyboard (pool slots such as "Any meal" use a
different member for each unit), and checks the bundle, its reward (money, item, recipe, the three hats), the
room and the Last Seat (locked until the last other bundle). A bundle that cannot be filled is reported as a
FINDING. One screenshot per room.

`node scripts/playtest/smoke.mjs` (about 75 seconds) opens the newer scenes once each, including the
hat box Collections row, buying and placing the Furniture Catalog, taking a copy, and the
morning report, and fails on any console error.

`npm run playtest:sweep` opens every festival and every heart event in the real game, in parallel browser
pages (`WORKERS`, default 4), through `farmState`. A festival: walking in (through the gate to the green or hedge,
or into the place; no invitation), its counters and the festival map (panels, the way out), and the state after leaving (clock, visit recorded, hat, the
farm running and the farmer moving). A heart event: sets hearts, flags, weather, season and a time inside its
window, goes to the map and walks to the event's place so it starts by itself, steps through it with Enter
(one run; `BRANCHES=1` adds a run per choice answer), then checks the reward, the seen record and that it does not
start again the next day. Every problem is a FINDING in the table printed at the end and in
`playtest-out/sweep.json`; console and page errors count. Env: `ONLY=<id part>`, `KIND=festival|event`, `TRACE=1`. The sweep always re-runs itself under
`systemd-run --user --scope` with a hard cap (`SWEEP_MEM`, default `6G`; this machine has 15 GB; `SWEEP_CPU`, percent, default `800` = 8 cores), because
uncapped sweeps froze the machine; without systemd-run it refuses to start unless `SWEEP_UNCAPPED=1`. Chrome runs lean
(fewer threads, no GPU). Each finished run is appended to `playtest-out/sweep.jsonl`; `RESUME=1` skips the ids already there
and merges them into the final `sweep.json` (a fresh run starts a new file).
Screenshots: `playtest-out/shots/sweep-*.png` (every festival, a sample of events). A full run of 308 took 62 minutes at 3 workers with the branches (2026-11-17); the default is now 6 workers and no branches.

Dev hooks the scripts can call: `window.farmGive(id, n)` adds items (returns
`"ok"`, `"unknown"` or `"full"`), `window.farmMoney(n)` adds money,
`window.farmWalk(x, y)` starts the tap route to a tile (false when there is no
route; `farmDebug().walking` is true until it ends), `window.farmBlocked()` lists
the tiles the farmer cannot stand on now, `window.farmState(patch)` jumps to a state in one
call and restarts the scene (keys: `day` or `season`/`dayOfSeason`/`year`, `money`, `items`,
`skills` (levels), `hallRooms`, `hallBundles`, `flags`, `hearts`, `minutes` (clock), `weather`, `eventsSeen`,
`map` and `entry` (stand on that map); returns `{problems}`; see
`src/core/statepatch.ts`; `node scripts/playtest/state.mjs` checks it). `window.farmStage(name)` starts a
NEW game at a named stage (`src/content/stages.json`, in the last save slot; `window.farmStages()` lists
them): `new-game`, `day-28-first-bundle`, `season-summer|fall|winter`, `year-2-spring`, `hall-1` to `hall-6`
(`hall-5` leaves the Last Seat open), `mines-30|60|100`, `courting`, `engaged`, `married`, `married-child`,
`married-two-children`, `<festival>-eve` (hat-parade, seedswap-fair, cake-day, lamplight-evening,
harvest-showing, frostday, midwinter-feast), `hollow-eve-eve-odd|even`, `night-market-eve`,
`night-market-evening-1|2|3`, `fishing-reed-pole|hazel-rod|heron-rod|hearthwell-rod`, `late-game-100`.
Any script that uses `launch()` takes `--stage <name>` (or `STAGE=<name>`) and starts there; `node
scripts/playtest/<script>.mjs --stage married`. By hand, the
debug menu (`docs/design/42_debug_menu.md`) opens with the backtick key or the
DBG button. Both exist in dev builds only.

Screenshots and saves go to `playtest-out/` (git-ignored).

Settings, as environment variables:

- `BASE_URL`: the dev server, default `http://localhost:5173/`.
- `CHROMIUM_PATH`: use this browser instead of the one Playwright installed.
- `DEVICE_CDP`: drive Chrome on a real Android tablet instead of a headless
  browser. Connect it with USB debugging, then run
  `adb reverse tcp:5173 tcp:5173`, open `http://localhost:5173/` in Chrome on
  it, and `adb forward tcp:9222 localabstract:chrome_devtools_remote`. Set
  `DEVICE_CDP=http://localhost:9222`. Close other game tabs on the device
  first. Works for `npm run playtest:touch`.
- `PROFESSION`: `1` (default) or `2`, the key pressed when a skill reaches level 5
  and the profession scene opens.
- `MAX_DAY`: stop after this day, default 84 (the calendar wraps into year 2).
- `SPEED`: run the world this many times faster (the dev build reads `?speed=N`,
  see `FarmScene`). It scales walking, the clock tick and the axe repeat. The
  bot walks with the game's own tap route (`window.farmWalk`, see "Walking"
  below), so it no longer times key holds and speeds up to 4 are reliable for
  the persona runs (checked at 2 and 4, see "Walking"). Above 4 is untested.
  Not checked with `playtest:touch`. For rules and balance use `npm run sim`.
- `SEED`: a number that makes `Math.random` repeatable in the browser, so two
  builds see the same weather, forage and trees. Timing still varies, so runs
  are close, not identical. Compare final counts only: findings pile up on the
  last day, so a count read mid run says little. To compare a branch with
  `main`, check `main` out in a second worktree, run its dev server on another
  port, and point `BASE_URL` at it.

The three runs can go at the same time against one dev server. Each persona
writes its own `save-<persona>.json` and `<persona>-*.png` files, so they do not
collide. This was checked on 2026-10-31 on the owner's machine (48 cores): all
three ran together and the in-game results were unaffected, only real time was
longer. Not checked: running `playtest:touch` or `playtest:late` alongside them.

To run them in parallel from a shell, send each to a log and a done marker, then
read the logs when the markers exist:

```bash
for p in expert intermediate casual; do
  nohup bash -c "npm run playtest -- $p > /tmp/pt-$p.log 2>&1; touch /tmp/pt-$p.done" &
done
```

Read `FINDINGS:` at the end of each log. Expect about 10 to 30 minutes each.

A run of "no stand tile for x,y" script errors means the bot used the wrong map,
not that the game is broken. `useAt` and `walkTo` plan on the map the bot is on,
so read it from the game first (`here = d.map` in `lib.mjs`). This bit after the
hall became a walkable map.

## Walking

`Bot.walkTo` asks the game to walk (`farmWalk`) and waits until `farmDebug().walking`
is false. If that fails it falls back to timed key holds (`holdAxis`), which is
the old, unreliable path. Before it plans, the bot reads the game's blocked tiles
(`farmBlocked`, in `refreshMap`), so rocks, machines, sprinklers and felled
trees count as the game counts them.

Why walking failed before (#333): the bot's own map knew only the walls and the
trees in the map file. It did not know about rocks or other things placed on the
farm, so it picked a stand tile (or a path) that the game had blocked, and no
key hold could get there. The same tiles failed again and again for that reason.
It was not frame timing. The key-hold timing was also fragile at speed, and the
tap route replaces it. `tapVector` in `FarmScene` now allows for the larger step
at `?speed=N`, so it does not step over a waypoint.

Two more causes of stalls were in the bot, not the game:

- The game opens the Greencoat (the morning the mines open, day 5), the cave
  choice and the orders intro by itself. They pause the farm, so every walk
  timed out. `Bot.dismissModals` closes them with Escape before each walk.
- The shop rows were found by guessing the order (crop list order for seeds,
  backpack order for sales). The game sorts them (seeds by price, goods by
  name), so the bot bought and sold the wrong things. `rowOf` in `play.mjs` now
  finds a row by its label (`window.farmItemName` gives the display name).

Measured on 2026-11-08, to day 17, three or four runs at once on 48 cores:
expert at 4x, 0 walk failures and 0 retries (9.4 minutes, was 163 minutes to
day 84 with 67 failures); expert at 2x, 0 and 0; intermediate at 1x, 0 and 0
(8.7 minutes); no findings in either full run. Real time per day at 4x is not a
quarter of 1x, because the bot's polling and the game's own pauses do not
scale. Casual at 4x still reports "energy never ran out during overdo" and
"morning energy after pass-out": at 4x the clock reaches 2 am before the energy
runs out, so that persona's pass-out checks are valid at 1x only.

If a walk fails now, look at `farmBlocked()` and the plan first.

Found 2026-11-14 (priorities item 6b):

- Tiled JSON stores an object's kind as `class` in some maps and `type` in others (the farm uses
  `type`). `lib.mjs` read only `class`, so the bot knew no exits or trees on the farm. That is why the
  greenhouse ruin door (26,13) was picked as a plot cell. It now reads `class ?? type`.
- The expert's day 5 east-door failure: the Greencoat story screen opens by itself that morning and
  pauses the clock and swallows keys. The store-opening wait never ended (10 minutes) and the Action
  key at the door was lost. `enterStore` now dismisses modals while it waits, and `walkThrough` does
  before the door and retries once. Not a game bug.
- A bot "boxed in" at 22,43: trees spread and regrow on the farm, and the bot never cut its way out.
  A player can chop out, so it is a bot limit. `walkTo` now calls `Bot.clearWay` when there is no
  path (axe, then pickaxe, held until the tile is free). `node scripts/playtest/boxed.mjs` (about 20
  seconds) walls the bot in on four sides and checks it gets out. The original 22,43 case was not
  reproduced (it needs an intermediate run past day 31), the static map has free tiles around it.

## Run of 2026-12-02 (84 days, expert, 4x)

`SPEED=4 SEED=11905 MAX_DAY=84 npm run playtest -- expert` on `main` at d135dc1d (first glimpse art
on the spring farm). 236.5 minutes, every day played, 0 pass-outs, final money 10,648 (4,333 at the
end of spring), skills farming 1,190 and foraging 826. No bundle finished; 9 were part filled.
105 findings, all read as bot gaps, none as game bugs:

| Kind | Count | Reading |
| --- | --- | --- |
| Script error: no "Potato seeds" or "Parsnip seeds" row in the shop (days 57 to 79) | 20 | `seasonOf` in `play.mjs` knew only spring and summer (from the two season M2 build). On fall 1 the bot's own count went back to "spring 1" while the game said fall, so it asked for spring seeds and planted nothing all fall. The main reason no bundle finished. |
| Could not face a tile after 4 turns | 53 | The bot stops one tile past its stand tile at 4x and faces the wrong tile. Mostly the plot at 14..20, 11..13 on days 1 to 5. Old 4x weakness. |
| Script error: could not reach a tile | 4 | Same cause, days 2 to 5. The 2026-11-01 run had 67. |
| Forage not collected, empty message or "You are not tired." | 8 | Follows a failed face; the use key hit something else. |
| Backpack full on forage or harvest | 13 | Summer and fall: the bot does not sell or stash before its pack fills. |
| Day 1: shop did not open | 1 | Not looked into. |
| Day 6: door map mismatch, then "select 0 got 8" | 2 | Also seen 2026-11-10b. Not looked into. |
| Day 10: store shut for the Hat Parade, then no path to 1,61 | 2 | The bot stayed on the farm and walked to the Hearthwell exit tile as if it were in the village. A festival day gap in the bot. |

Fixed after this run: the season count (four seasons, a fall crop plan) and selling or stashing
before the pack fills. Left as known bot weaknesses: the 4x overshoot and the one-off errors. If the
overshoot keeps hiding things, slow the bot only for the last tile of a walk.
The season now comes from the day (four seasons of 28 days, wrapping by year, the ids of
`crops.json`); winter has no crop plan and plants nothing. Before a harvest or forage sweep the bot
checks its pack: under 4 free slots it makes a shop trip first and sells what no open bundle needs.

## Run of 2026-12-03 (stopped at day 26, expert, 4x)

`SPEED=4 SEED=11905 MAX_DAY=84 npm run playtest -- expert` on `main` at eb0b3ebb (the bot fixes
above: four seasons, selling before the pack fills). Stopped by the owner at day 26 (spring 26)
after 106 minutes, before a suspend; log `playtest-out/expert-84-2026-12-03.log` (git-ignored).
Money 2,878 at day 26 (the 2026-12-02 run had 4,333 at the end of spring). Hall: spring foraging
4, woodland 2, rare finds 1, spring crops 3, quality crops 1; no bundle finished. 82 findings:

| Kind | Count | Reading |
| --- | --- | --- |
| Could not face a tile after 4 turns | 57 | The old 4x overshoot (as 2026-12-02). |
| Forage not collected, empty message | 12 | Follows a failed face. |
| Script error: could not reach 14,12 (days 1 to 7) | 5 | **New, costly:** on days 2 and 7 the bot's walk to the plot stalled (stuck at 45,31 and at 23,12, `hookWalk timed out` again and again) for about 15 minutes real, until it passed out at 2 am (findings "day after sleep is 3, expected 4" and "is 8, expected 9", 2 of them). Money stayed near 99 from day 3 to day 9. Not looked into; a path or blocked tile near the plot on the first glimpse farm, or the bot's walker. |
| Day 10: door to Hearthwell shut for the Hat Parade | 1 | The festival day gap seen 2026-12-02. |
| Day 26: browser closed | 1 | The owner's stop. |

The pack fix works: the bot made 8 selling trips ("pack has N free slots") and no pack full
finding came up. The four season fix was not reached (spring only). Next: find why the walk to
14,12 stalls, then rerun the 84 days overnight.

## Smoke test

`node scripts/playtest/smoke.mjs` (about 60 seconds) opens the newer scenes in a
fresh game and fails on any console or page error: collections and achievements,
the smithy (cracks a geode), the carpenter list, the mailbox (one letter), the
request board and the open requests list, the village green and hedge maps
(walks a few tiles), and mine floors 11, 26, 45, 85, 100 and 120. Screenshots go
to `playtest-out/shots/smoke-*.png`. It does not test festival play (the
festival scene only opens on a festival day), buying furniture or decor, or
walking in the mine.

## Personas

- `expert`: knows every bundle, plants each bundle crop on day 1, forages every
  day. The fastest path.
- `intermediate`: knows the bundles, farms a small patch, forages on most days,
  batches shop and hall trips, sometimes forgets to water.
- `casual`: plays about 3 days in 4, sells everything it picks, forgets to
  water, and once works until the energy runs out. Deliberately harsh: a check
  on the floor.

Results from the first runs are in `docs/design/08_playtest_personas.md`. Rerun
all three after a change to prices, bundles, growth or energy.

## Files

- `lib.mjs`: browser launch, pathfinding walk, facing and tool use. It also
  answers the profession scene (key 1, or `PROFESSION=2`) after a use (C) or action (X) key press.
- `play.mjs`: the daily routine and the personas.
- `late.mjs`: the stay-up-late test.
- `wood.mjs`: the wood persona.
- `smoke.mjs`: the smoke test of the newer scenes.
- `touch.mjs`: the touch persona. It uses the Chrome DevTools protocol to send
  real multi-touch events. It is an emulator: it cannot judge how the targets
  feel under a finger, the frame rate, or Android Chrome's own behaviour.

The farm layout in `play.mjs` (soil rows at y 11 and 13, aisle at y 12) matches
`src/content/maps/farm.json`. Update it if the map changes. The scripts read
every map's walls, doors and trees from the JSON, so only fixed tiles need a
check: the door stand tiles (farm house door 6,6, hall door 6,21, house exit
33,31, hall exit 23,18) and the bed (20,19 in the house).

Doors open on a click or Action, not on a walk through: the scripts stand on the
tile before a door, face it and press Action (`walkThrough` in `play.mjs`,
`actTool` in `touch.mjs`).

The game canvas is the window (note 64), not a fixed 960 by 540. `touch.mjs`
reads each target through its scene camera (`targets`), so it works at any
window size. `mouse.mjs` converts tiles through the farm camera.

`node scripts/playtest/combat.mjs` (about 30 seconds) takes the trainer's starter, swings at the
dummy, fights a creature on mine floor 1 and is knocked out, checking health, the report and waking at home.

`node scripts/playtest/forest.mjs` (about 50 seconds, `npm run dev` running; set
`BASE_URL` if the dev server took another port) walks from the farm's north exit
into the Forest, checks its own trees, rocks and forage are swapped in, fells a
grove tree, picks forage, passes the night away from the farm and leaves by the
south road.

`node scripts/playtest/secret-woods.mjs` (about 25 seconds, `npm run dev` running)
grants a steel axe, starts at the Forest's `from_secret_woods` entry (a scene
restart, not a walk), checks the log is solid, chops it for 8 Hardwood, leaves by
the west exit into the Secret Woods, chops a large stump for 2 Hardwood, sleeps
and checks the stump and forage are back.

`node scripts/playtest/delta.mjs` (about 80 seconds, `npm run dev` running) leaves the
farm by its south exit into the River delta, casts a rod on the marsh lake, the river
channel and the sea (checking the fishing screen opens on that water kind and a bite
from that table is rolled), buys a rod at the fisher's counter, finds the tide pool
footbridge shut, mends it with 300 wood and crosses, then sleeps.

`node scripts/playtest/green-hedge.mjs [green|odd|even]` (about 90 seconds, `npm run dev` running)
takes pictures of the Harvest Showing by day and night and of Hollow Eve in both years, times the
way into each maze, walks it to the chest with the arrow keys and opens it.

`node scripts/playtest/mountain.mjs` (about 80 seconds, `npm run dev` running)
leaves the Forest by its east exit onto the Mountain, finds the rockfall shut before
Spring 5, casts a rod on the lake and the river, sets day 5, walks through the cleared
rockfall to the mine mouth, goes into the mine hall and back out, then sleeps. It
does not play the farm's walk to the Mountain (a scene restart stands in for it).

`node scripts/playtest/forge.mjs` (about 40 seconds, `npm run dev` running) walks to the
Mountain's forge door, goes in, uses the smith's counter (the dwarf sells and buys ore and sells weapons),
comes out, then speaks to the stonekeeper in his yard over the footbridge. A scene
restart stands in for the walk from the Forest.

`node scripts/playtest/quarry.mjs` (about 60 seconds, `npm run dev` running) finds the
Mountain's east bridge out, finishes the Foragers' Shelf by state, crosses into the
Quarry, speaks to the stonekeeper at his camp, breaks a rock with the pickaxe, then
sleeps and checks that nodes came back and the morning report told of the bridge. A
scene restart stands in for the walk from the Forest.

`node scripts/playtest/cove.mjs` (about 60 seconds, `npm run dev` running) finds the
delta's ferry a wreck, repairs it by the `cove-open` world flag (the Water room bundles
are not written yet), steps on the boat to the Lake cove, casts a rod on its water,
opens the hidden treasure chest on the ledge (and finds it bare the second time), sleeps,
then steps back on the boat. A scene restart stands in for the walk to the dock.

`node scripts/playtest/hearthwell.mjs` (`npm run playtest:hearthwell`, about 2 minutes,
`npm run dev` running) leaves the farm by its east exit, walks to the hall and sawmill doors
and back, uses the carpenter, the Help Wanted and Orders boards, goes into the store and smithy and uses
their counters, visits the healer, inn, library, hatter, the Outpost and its rooms and the
three burrows, reads the two Outpost boards, then goes out by the Mountain and delta exits
and back, and home.
A scene restart stands in for the first step onto the farm only.

`node scripts/playtest/beach-elf.mjs` (`npm run playtest:beach-elf`, about 2 minutes,
`npm run dev` running) walks the Beach dunes to Thalwen's cottage door, goes in, opens the
pin stall, is refused the Homeward pin with 100g, buys it with a full purse, is refused a
second, and walks out. A scene restart stands in for the walk from the farm.

`node scripts/playtest/farmstead.mjs` (about 60 seconds, `npm run dev` running) walks
the Forest's roads to the keeper's door, goes in, buys a young chicken at the counter
(a coop is set by state), comes out, goes into the hermit's tower and speaks to her,
then reads the Wanderer's camp fire. A scene restart stands in for the walk from the farm.

`node scripts/playtest/greenhouse-smoke.mjs` (`npm run dev` running) checks the greenhouse
(#602, #634): the ruin door is shut, the Larder repairs it, the player digs, plants and
waters inside in winter, a sprinkler waters overnight, a fruit tree bears indoors, and the
greenhouse moves at the carpenter with its contents.

`node scripts/playtest/artsheet.mjs` (`npm run dev` running) is the art sweep, not a test.
It writes `playtest-out/shots/art-sheet.png`, `art-figures.png`, `art-world.png` and shots
of the farm, forest, Hearthwell, two mine floors, coop, barn and riding. `SHEETS_ONLY=1`
writes only the sheets (about 5 seconds); `ONLY=coop,barn` shoots only some places. Outdoor
shots take about a minute each.

`npm run playtest:marriage` (about 15 seconds): courts, proposes, sleeps to the wedding and plays it, checks the
daily kiss, then files, cancels and refiles a divorce and sleeps to the end of the marriage. State is set with
`farmState` and the core rules, so it checks the wiring and the scenes, not the walking.

`npm run playtest:shrine` (`npm run dev` running) plays the ancestors' shrine scene (note 83).

`node scripts/playtest/family.mjs` (about 10 seconds, headless): from the "married" stage, asks for a child and lets it
arrive, divorces, sleeps to the end of the marriage and courts the ex again. `node scripts/playtest/spouse-day.mjs [stage]`
prints where the spouse is through the day as text, one line per change (`FROM`, `TO`, `STEP` in game minutes, `ALL=1` for every line).

## Tablet checks: text first

For hands-on checks on the debug app over adb (`tablet-lib.mjs`), read state as text and
take a picture only when the look is the question. Full-size screenshots flood the
context window.

- `node scripts/playtest/probe.mjs 7:30 9:30 10 linnet` prints where a villager is by the
  schedule, one line per 10 game minutes (`window.farmWhere`). Probe first, and look
  only where the lines change.
- `node scripts/playtest/shot.mjs out.png --at 490,510,530 --crop 120,290,980,620` jumps
  the clock, crops, shrinks and tiles the frames into one small file. Read only that file.
- `node scripts/playtest/wedding-morning.mjs` runs the "engaged" stage (house tier 1)
  through the nights to the wedding and prints one line.
- Clock jumps use `farmState({minutes})` in multiples of 10. A jump restarts the scene,
  so it cannot show a walk between two frames; watch in real time for movement.

`npm run playtest:wall-lever` opens Maren's slayer wall list, claims and buys a reward, then flips the floor 120
dangerous mode lever (stage `mines-120`): a flip is pending until the day ends, flipping back cancels it. About 15 seconds.

`node scripts/playtest/shop-one.mjs` works the shared shop screen (note 153) by mouse and by touch: the store, its
stalls and corners, and the smithy's question and three screens. Put `STILL=1` before any script to keep an edit
elsewhere from reloading its page.

`node scripts/playtest/visual-screens.mjs` works the picture screens (note 167) with a finger: each one opens, does
its main action by tap, and shows words under a held finger without acting. `ONLY=furnace,hats` runs some cases.
`visual-screens-two.mjs` does the same actions as a guest in a hosted game (two pages in one browser).

Guest screens (note 108, group 1) have no browser run: a browser cannot host. Their headless playtest is a
Vitest file over real sockets, `npx vitest run tests/screens-socket.test.ts --maxWorkers=4` (about 2 seconds): a
host and two guests; a guest opens the shop (refused too far away, then accepted at the counter) and buys, ships
through the bin, and moves items in a chest while a second guest is told the chest is in use. The rules are
covered by `tests/screens.test.ts`.

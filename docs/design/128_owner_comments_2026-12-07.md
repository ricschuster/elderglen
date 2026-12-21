# 128 Owner comments, 2026-12-07

Status: open. Comments from the owner's play, written down to act on later through a
sub-agent. Nothing here is investigated or settled yet.

## Comments

1. "Restart this day" does not let the player spawn at the farm.
2. Spawn: for something like this, the player should start next to the bed they sleep in.
3. Moving between maps takes a long time. Find the cause, then discuss with the owner how
   to speed it up before building anything.
4. Village map: the rivers are too straight. Make them meander.
5. Village map: the right river arm should be wider than the left one. The right one leads
   to Ring 2; it would be weird if it were narrower than the left one.

## Built

Comments 1 and 2. Cause: the night record carried no spot (`at`), so `resumeAt` returned
nothing and a restarted day (and Continue from a night record) fell to the farm's default
start, whichever bed the player slept in. Fix: `saveNight` (`src/core/records.ts`) now
writes `at` as the home bed spot (`ownWakeSpot`, the same tile the normal morning uses), so
a restarted day starts beside the bed on its map. Older night records without `at` load as
before (the farm start). Test: `tests/records.test.ts` ("restart this day"). Playtest:
`scripts/playtest/restart-day.mjs`. Not covered: in a session a guest's night record is
never written, so guests are unchanged.

## Next

- Comments 1 and 2: one sub-agent package. Reproduce first, then fix so a restarted day
  starts next to the bed slept in.
- Comment 3: a sub-agent measures and reports the cause only. The owner and Claude discuss
  the options before any build.

## Comment 3: measured

Measured 2026-12-07 with `scripts/playtest/map-change-time.mjs` (dev server, headless
Chromium, software GL, fresh game; times from the travel call to the first frame after
`create`, no CPU profile running; a second run with the profiler on agreed within about
10 percent). Production build not measured: the script needs the dev `window.__game` hook.
The work is single-thread JavaScript, so a minified build should cost about the same, but a
real GPU may shave the texture uploads (about 5 percent of the total).

| Change | Total ms | Fade out | Scene create | Biggest costs in create |
| --- | --- | --- | --- | --- |
| farm to hearthwell | 5850 | 600 | 5100 | ground art pass 4200 (grass tones 3100), map check 750 |
| hearthwell to general-store | 1130 | 300 | 770 | map check 720 |
| general-store to hearthwell | 4700 | 210 | 4400 | ground art pass 3500, map check 720 |
| hearthwell to farm | 2900 | 210 | 2520 | ground art pass 1570, map check 715, shade/woods floor 450 |
| farm to house | 1080 | 220 | 830 | map check 730 |
| house to farm | 2730 | 230 | 2410 | same as hearthwell to farm |
| farm to hearthwell again | 4480 | 240 | 4180 | no change: nothing is cached |

The fade is 200 ms by design (the first number is higher only because of the first frame
hitching). Everything else is `FarmScene.create` running on the main thread, so the screen
is frozen while it runs.

### Cause in plain words

Every map change restarts the scene and repaints the whole map from nothing, even when the
player was on that map a moment ago. For outdoor maps the cost is the ground pass
(`paintGround` in `src/scenes/art-terrain.ts`), mostly `paintGrassTones`
(`src/core/grasstones.ts`: `grassZones`, `sortedOn`, `zoneNoise`, `deepPixels`, plus
`meadowDecor` and `softenSunlit` in `src/core/meadows.ts`), which does per-pixel noise and
sorting work over the whole map. Bigger maps cost more: Hearthwell is about 4 to 5 s,
the farm about 2.5 s. On top of that, every `create` calls `maps.problems()`
(`src/scenes/FarmScene.ts` line 688, `src/core/maps.ts` line 112), a content validity check
that flood-fills every map (`reachable`, `src/core/map.ts` line 583). It costs about
0.7 s on every change, including to a small interior, and gives the same answer every time.
Texture uploads (`drawImage`, `texImage2D`) are small, 300 to 500 ms on Hearthwell. Tree and
object counts did not show up in the profile.

### Options for discussion (not decisions)

- Run the map check once at startup or in tests only, not on every create. Saves about
  0.7 s on every change; interiors drop to about 0.4 s. Smallest change.
- Cache the painted ground canvases per map and season (and tier), and reuse them when the
  player returns. Saves most of the 1.5 to 4 s on outdoor maps from the second visit, not the
  first. Costs memory: one full-map canvas per cached map.
- Make the grass tone pass cheaper (precompute the zone noise, cheaper sort, work in typed
  arrays, or paint at lower cost per tile). Saves perhaps half of the 3 s on Hearthwell, for
  every visit including the first.
- Paint the biggest maps ahead of time while the player is on a neighbour map (idle time, or a
  worker with an offscreen canvas). Hides most of the wait; more complex.
- Keep the scene alive and swap the map instead of `scene.restart`. Saves little by itself
  (the art still has to be made); useful only together with caching.
- Show a short loading frame or keep the fade held while painting. Does not shorten the wait,
  only makes it look intended.

### Owner's decision (2026-12-07)

Build in this order, each its own package:

- **MC1 Map check once.** `maps.problems()` runs once per game start (or only in dev and
  tests), not on every `create`. The tests keep checking every map.
- **MC2 Cache the painted map.** Keep each painted map's art per map, season and house tier
  (and anything else that changes the picture, such as the hall restored) for the session,
  and reuse it on return. Anything that changes the picture drops that map's cache entry.
  Bound the memory (keep the most recent few outdoor maps).
- **MC3 Cheaper grass tones.** After MC1 and MC2: make `paintGrassTones` and the meadow passes
  cheaper so first visits are faster too, with the picture unchanged pixel for pixel or the
  owner's look at any difference.

### Built: MC1 and MC2

Measured with `scripts/playtest/map-change-time.mjs` (dev server, headless Chromium, software
GL, `PROFILE=0`), before and after on the same branch. Scene create in ms (total to first
frame in brackets).

| Change | Before | After |
| --- | --- | --- |
| farm to hearthwell (first) | 5180 (5860) | 4260 (4950) |
| hearthwell to general-store | 840 (1210) | 60 (440) |
| general-store to hearthwell | 4460 (4780) | 1480 (1770) |
| hearthwell to farm | 2630 (3030) | 1040 (1420) |
| farm to house | 800 (1040) | 45 (290) |
| house to farm | 2380 (2700) | 1000 (1320) |
| farm to hearthwell again | 4180 (4500) | 1430 (1720) |

What was done:

- **MC1.** `FarmScene.create` runs `maps.problems()` once per game start (a module flag), not
  on every create. `tests/maps.test.ts` and the per map tests still call it for every map.
  Saves about 0.7 s on every change.
- **MC2.** The painted art is not one block: the passes mix canvas pixels with live sprites,
  the soil layer, ambient sources and module state (`art-terrain.ts`, which another change
  is editing), so a whole canvas could not be reused without risking a different picture.
  Instead the slow steps that are pure functions of the map's cells are remembered, in the new
  `src/core/mapcache.ts`: `grassZones`, `softenSunlit`, `meadowZones`, `meadowDecor`,
  `meadowTufts` and `deepPixels`. Each key holds everything the step reads: the map id, every
  grass (and farmland) cell, the stamp sizes, and a hash of the density, zones or mask it is
  given. So there is nothing to invalidate by hand: a season change reuses the entry (these
  steps do not read the season), and a tier upgrade, a restored hall, a farm edit or a
  festival layout changes the cells and so makes a new entry. Four entries per step at most
  (least recently used out first), about 1.6 MB each on Hearthwell, so a few tens of MB.
  Callers get copies, so nothing can change a shared entry. Sprites, ambient, soil layer
  and fades are rebuilt every create as before.
- **Sameness.** A hash of every painted `mapart-*` canvas (the ground, the 88 px meadow
  chunks) on farm and hearthwell, on the first visit and on the return, is identical between
  the old code and the new (21 KB of hashes, byte for byte). Screenshots (whole maps, same
  camera, old versus new and first versus return) differ in 0.1 to 1 percent of pixels in the
  same way as two runs of the old code do (sprites, water glints, ambient motion).
- **Left for MC3.** First visits still pay the compute (Hearthwell about 4.3 s). What remains
  on a return (about 1.4 s) is canvas drawing (`drawImage`, texture upload) and the pond and
  path edge shapes (`pondShapes`, `pathEdge`, `groundShape`), also pure and cacheable.

### Built: MC3 cheaper grass tones

Measured as for MC1 and MC2 (`PROFILE=0`, dev server, headless Chromium, software GL), before
and after on the same branch. Scene create in ms (total to first frame in brackets). Only the
first visit pays the grass tone compute; returns use the MC2 cache and do not change.

| Change | Before | After |
| --- | --- | --- |
| farm to hearthwell (first) | 3800 (4500) | 2240 (2850) |
| hearthwell to general-store | 56 (390) | 57 (400) |
| general-store to hearthwell | 1390 (1690) | 1410 (1730) |
| hearthwell to farm | 1030 (1370) | 1070 (1450) |
| farm to house | 43 (280) | 42 (310) |
| house to farm | 1010 (1320) | 1040 (1370) |
| farm to hearthwell again | 1420 (1720) | 1400 (1710) |

In the CPU profile of the first Hearthwell visit, `paintGrassTones` went from about 2830 ms
to about 1060 ms. What was done, all in `src/core/` with no output value, hash sequence or
order of float operations changed:

- **Zone noise.** `zoneNoise` made four variants hashes per pixel per octave; it now hashes
  the two lattice rows around a pixel row once and reads them from typed arrays.
- **Quantiles without a sort.** The quantile cuts of the zones and the mix masks sorted every
  grass pixel's noise (about 0.9 s). `quantilesOn` finds the two values each quantile reads
  by selection (Floyd and Rivest), so the cut values are exactly those of the sort.
- **Depth.** `computeDeepPixels` clamps rows and columns once instead of calling a closure for
  each neighbour.
- **Meadow clumps.** `computeMeadowDecor` checked each new clump against every placed one; it
  now checks those in nearby 32 px buckets, which gives the same answer.

Sameness: a temporary harness (not committed) ran the pure steps on the real farm and
Hearthwell maps, each with its own and a second seed (`zoneNoise`, `cellPixels`, `mixMask`
at five shares, `deepPixels` at five depths, `grassZones`, `softenSunlit`, `meadowPatches`,
`meadowDensity`, `meadowZones`, `meadowDecor`, `meadowTufts`, `grassDecor`) and hashed every
output: 89 hashes, identical before and after. In game, a hash of every painted `mapart-*`
canvas on the farm and Hearthwell, first visit and return (1480 canvases), is identical
before and after, byte for byte; two runs of the old code gave the same file.

Left as follow-ups: the recolour loop in `paintGrassTones` itself (`art-terrain.ts`, a `Map`
lookup per pixel, about 0.3 s on Hearthwell; not touched because another change edits that
file), the pond and path edge shape cache (`pondShapes`, `pathEdge`, `groundShape`), and
garbage collection from the full map float arrays (likely much of the 1.7 s the profile does not attribute).

### Built: MC3b edge shape cache and recolour table

Two follow-ups of MC3, with no change to the picture:

- **Edge shape cache.** `pondShapes`, `pathEdge` and `groundShape` are remembered with
  `mapcache.ts` as MC2 did for the grass zones: the key holds the map size, the map id or seed
  and every cell the step reads (`cellsKey`), and for `pathEdge` also a hash of its two pixel
  masks. LRU 4; callers get copies (the pond's `owns` closure is immutable and shared).
- **Recolour table.** The per pixel recolour in `paintGrassTones` read a `Map` for every
  pixel; it now reads a small typed open addressing table (colour keys and rows in `Int32Array`).

| Map change (create ms) | Before | After |
| --- | --- | --- |
| farm to hearthwell (first) | 2290 | 2300 |
| general store to hearthwell | 1370 | 1120 |
| hearthwell to farm | 1090 | 920 |
| house to farm | 965 | 815 |
| farm to hearthwell again | 1460 | 1095 |

The first visit is unchanged (it fills the caches); a return visit is about 250 to 350 ms
faster.

Sameness: the temporary harness (not committed) hashed the pure steps of MC3 plus the three
shape functions on the real farm and Hearthwell maps, each called twice (a miss, then a hit):
all hashes identical before and after, including every pond's `owns`. The in game hash of every
`mapart-*` canvas (1424 canvases, farm and Hearthwell, first visit and return) is identical
before and after, byte for byte.

### Measured: garbage collection on map changes (2026-12-21)

The MC3 follow-up guessed that garbage collection from the full map float arrays was much of the
unattributed time. It is not. A CDP trace (`devtools.timeline`, `v8`, GC categories) over the
changes of `map-change-time.mjs`, adding up the GC pauses on the renderer's main thread from the
travel call to the first frame, two runs, dev server, headless Chromium:

| Change | Wall ms (runs 1, 2) | GC ms (runs 1, 2) |
| --- | --- | --- |
| farm to hearthwell (first) | 2824, 2813 | 51, 46 |
| hearthwell to general-store | 568, 552 | 2, 2 |
| general-store to hearthwell | 1427, 1414 | 53, 50 |
| hearthwell to farm | 1302, 1320 | 7, 7 |
| farm to house | 338, 359 | 0, 0 |
| house to farm | 1288, 1297 | 49, 49 |
| farm to hearthwell again | 1430, 1308 | 8, 9 |
| hearthwell to farm again | 1292, 1278 | 50, 44 |

GC is at most about 4 percent of a change, under the 10 percent bar, so no scratch arrays were
added and no code changed. Concurrent GC on other threads is not counted. The unattributed time
is elsewhere (likely canvas drawing and texture upload, not measured here).

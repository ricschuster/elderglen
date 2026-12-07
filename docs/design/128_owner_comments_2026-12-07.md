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

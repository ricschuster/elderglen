# 129 Night lights look

Status: settled and built 2026-12-12 (owner). PRIORITIES item 8.

## The problem

Found 2026-12-11 in a throwaway night render. The night is a flat `0x0a1030` rectangle at
up to 0.5 alpha over the whole map (`FarmScene`, depth 1000). It greys colours out, and
flames and lit lantern faces under it go dull. The glow is four flat rings of `0xffd27a`
painted over the wash (`paintGlow`), so the dark stays under the light and it looks hazy.
`onlyAtNight` is stored on every light but never read, and is false on all of them. The
darkness stops deepening 30 minutes after nightfall. Cottage windows already draw their lit
panes and spill above the wash (`src/scenes/ambient.ts`) and are not part of this change.

## Stardew reference (owner's screenshots, 2026-12-12)

Eleven shots in the git-ignored `docs/reference/stardew/screenshots/night/`: the farm at
09:10, 15:20, 19:00, 20:00, 22:00 and 01:00 with a lamp post, brazier, campfire and torch;
the town at 10:40 and 21:00; a mine floor; the glow ring on and off at 22:50. Measured as a
black box, colour ratios night against 15:20 in the same spots (SC-239 to SC-242):

- **Darkness takes away red and green, not blue.** House wall (173, 89, 58) by day,
  (44, 8, 61) at 22:00, (18, 1, 59) at 01:00; bare ground the same way. Shade turns a
  saturated blue and purple, never grey.
- **It deepens all night.** 19:00 is barely darker than day (red 0.9, green 0.85), 22:00 is
  strong (0.3, 0.15), 01:00 close to black blue (0.2, 0.03).
- **Lights lift the darkness and warm the ground.** Inside a pool the ground is back to its
  day red and green, and blue drops to near zero, so lit ground reads warmer than by day.
  Overlapping pools merge into one. The glow ring lifts fully to about 3 tiles and fades out
  by about 9.
- **Flames are not drawn over the dark.** They sit at the centre of their own pool, so they
  look as by day. The farm lamp post's globe is lit day and night, with a small soft halo at
  night. Town street lamps are unlit by day and lit at night.
- **Campfires and braziers are placed unlit** and the player lights them. The torch is lit.
- **Mines:** near black away from the lights, with soft yellow green pools.
- **Rain (added 2026-12-12, SC-247, Claude's run in the owner's game):** a rainy spring day
  starts and finishes its fade at the same times as a clear one (about 18:00 to 23:00), but
  the night is a different colour: open ground keeps about 0.0, 0.28 and 0.8 of its rainy
  day red, green and blue, a lighter grey teal, where the clear night goes to about 0.0, 0.0
  and 1.0, a deep blue violet. Light pools look weaker in the rain. Our night ignores rain;
  open below.

## Rulings (owner, 2026-12-12)

1. **Glow model: cut-out plus warm tint.** A light lifts the darkness in a smooth falloff,
   with a faint warm centre (blue taken down a little more than red and green). The night
   becomes a light map, not a flat rectangle.
2. **Bright parts: pool plus lamp halo (Stardew).** No emissive pictures. The pool lifts the
   dark at a light's centre, so its flame keeps its day colours. Lamp posts and lanterns add a
   small soft halo around the lit head when lit.
3. **Night colour: a blue shift tuned to our look.** Red and green drop more than blue, as
   Stardew, but gentler, so the night stays an earthy blue teal (note 125, version 3) rather
   than a strong purple. Mocks `nl1-night-colour.png` and `nl2-night-colour.png` (review folder),
   our farm at 3x beside the Stardew shots. **Owner picked F, dark with a wine lean:** at full night
   red, green and blue fall to about 0.13, 0.09 and 0.30 of day (multiply), so the shade bends plum
   and brown and the warm pools sit in it. D, E and F look close in a still; tune in game.
   **Lighter since 2026-12-27** (note 148): 0.24, 0.18 and 0.44, and rain 0.27, 0.32 and 0.44: a player could not find the door at ten in the evening. One step more the same day, to 0.36, 0.29 and 0.56, and rain 0.38, 0.42 and 0.55: in the delta a player could not see the farmer. **Owner, 2026-12-27: the lighter nights are okay to use.** The farmer has no light of their own: only a ring or the like gives one (owner, same day).
4. **Darkness curve: Stardew's times, then flat (Stardew; changed 2026-12-12).** The fade
   starts at 18:00 in spring and summer, 17:00 in fall and 15:00 in winter, rises over about
   4 hours 45 minutes (full dark about 22:45, 22:45, 21:45 and 19:45), then holds flat to
   02:00. Measured in the owner's game in all four seasons (SC-246, note 131). First ruled
   "deepens until 02:00" from the owner's night screenshots, which only showed it still
   deepening at 22:00; the all-day runs show it stops. Considered: Stardew's start with the
   deepening to 02:00; keeping our older nightfall times. Built (see Built).
5. **By day:** lamp posts and lanterns are unlit by day and light at dusk (`onlyAtNight` true,
   and read). They need an unlit picture each.
6. **Fires by hand (Stardew).** Campfires and braziers are placed unlit; using one lights it
   or puts it out, and the state is saved with the placed item. Lit, they burn day and night,
   and their pool shows only as it darkens. The torch is always lit. They need an unlit
   picture each.
7. **Pool size: Stardew size** (owner, from `nl2-pool-size.png`). About twice our data radii:
   torch 6, campfire and braziers 8, lamp post 12, worn ring 10 tiles (placeholders).
8. **Rain at night: its own colour (Stardew; added 2026-12-12).** On a rainy day the fade
   keeps the same times, but the night colour is a lighter, greyer teal than the clear wine
   lean F, blended in while it rains (SC-247, `rain-night-stardew.png` in the review folder).
   Placeholder `NIGHT_MULT_RAIN` about 0.18, 0.22 and 0.32 of day, tuned in game. Pools keep
   their size; Stardew's weaker pools in rain are not copied unless they look wrong in game.
   Considered: the same night as a clear day. Built (see Built).
9. **Rain by day: Stardew's grey-blue cast (Stardew; added 2026-12-12).** While it rains the
   whole outdoor view takes a grey-blue cast from morning to dusk, at Stardew's measured
   strength (SC-248): each channel scaled and offset, about red x 0.73 - 29, green x 0.79 - 3,
   blue x 0.78 + 52 (0 to 255; placeholders, tuned in game). Dirt turns slate, greens go teal.
   The rain night colour (ruling 8) sits on top of it after dusk, as Stardew's night ratios
   were measured against its rainy day. Indoors and the mines take no rain cast. Chosen from
   `rain-day-mock.png` (our farm at none, half and Stardew strength). Considered: half
   strength; no tint by day. Built (see Built).
10. **One dark reference for the sky, music, windows and pet** (owner, 2026-12-12). Music,
    cottage windows, lamps and pets switch at set points on the sky's darkness (`nightDepth`), so
    they move with season and the new curve. Fishing keeps its own times (`FISH_NIGHTFALL`) so
    fish odds do not change. Indoors keeps `darknessIndoors` for the room's own light (note 131).
    Considered: fixed clock times per season (Stardew, not checked); leaving the separate clocks.
    Built (see Built, N4).
11. **Mine light per band, with a darker variant on each band's last ten floors (Stardew)** (owner,
    2026-12-12). Measured in the owner's Stardew (normal mines, shots in the git-ignored
    `docs/reference/stardew/screenshots/mines/`): each band of 40 floors has its own light. Upper
    (floors 1 to 40): dark and warm, about 48, 25, 16 of 255 away from lights. Ice (41 to 80): bright,
    nearly daylight, cool, about 110, 165, 185. Lava (81 to 120): very dark, blue holds while red and
    green fall, about 35, 15, 57. The darker variants are fixed themes, not random, per the Stardew
    wiki's Mines page: 31 to 39 shadow floors (near black, about 23, 23, 26), 71 to 79 castle (not
    measured), 111 to 119 darker crimson (about 48, 14, 28). Considered: random dark floors (the
    first reading, wrong); one light for all floors (ours until now, `MINE_DEPTH` 0.55 grey purple).
    **Lighter since 2026-12-26** (note 148): a fresh player rated the first floors a 3 for darkness, and the owner wants no 3.
    Same colours, numbers in `mine-bands.json`.
    Built (see Built, N5).
12. **Light pools warm yellow (Stardew)** (owner, 2026-12-12). Lamps and torches read warm yellow at
    the centre, about 250, 190, 116, not salmon pink. Every pool (outdoors, indoors, mines) moves
    toward that. Considered: indoors only; leave as is. Built (see Built, N5).

## Build outline (built 2026-12-12, see Built)

1. **Light map.** A render texture the size of the camera view, filled each frame (or when
   the clock step or lights change) with the night colour for the darkness value, with each
   light's pool erased in a soft radial gradient and its warm centre drawn in. Composited over
   the world with a multiply style blend so blue holds while red and green fall. The exact
   blend is picked from the mock. Replaces the `night` rectangle and `paintGlow`.
2. **Curve.** `darkness()` returns a value that keeps rising to 02:00; the night colour per
   step is a small table (placeholder numbers in `docs/design/07_tuning_numbers.md`).
   Built after the ruling 4 change: the fade start per season becomes 18:00, 18:00, 17:00,
   15:00 (`NIGHTFALL` moves to one hour later than that, as `darkness()` and `nightDepth()`
   start an hour before it), and `nightDepth` rises to 1 over about 285 minutes, then holds.
3. **Radius.** A light's `radius` is the outer edge of its fade; full lift inside about a third
   of it. The `radius` values in `placeables.json` and the worn ring double (ruling 7).
4. **Halo.** A small soft sprite above the dark at the lamp's head, for lamp posts and
   lanterns, only when lit.
5. **Lit state.** `onlyAtNight` read for lamps; a `lit` flag on placed campfires and braziers,
   toggled by use; unlit stills for the five lamps and lanterns and the three fires.
6. **Mines.** The same light map at full darkness, near black, with the floor's lights as
   pools. The mine's own tint is checked in the mock.
7. **Not changed:** cottage windows (they keep drawing above the dark). Indoor maps get their own night (note 131).

## Next

The build, one sub-agent package for the light map, curve and radii, one for the lit state
and the unlit pictures. Then the owner's look in game, and the colour tuned there.

## Built (2026-12-12)

Rulings 1 to 4 and 7, build steps 1 to 4 and 6. `nightDepth`, `nightTint`, `NIGHT_MULT` and
`MINE_DEPTH` in `src/core/clock.ts` (`darkness()` unchanged, still drives audio and the cottage
windows). `FarmScene.drawGlow` fills a camera-sized multiply render texture with the night
colour and adds a warm pool per light; it replaces the rectangle, `NIGHT_ALPHA` and `paintGlow`.
Lamp halos at the head of the five lamps and lanterns (`HALO_HEADS`, estimated offsets). Radii
doubled in `placeables.json` and `rings.json`. Numbers in `07_tuning_numbers.md`; tests in
`tests/nightlight.test.ts`. Look script: `scripts/playtest/night-look.mjs`.

Rulings 5 and 6 and the unlit pictures followed the same day (bullets below).

- Unlit pictures for the five lamps and lanterns and the three fires: `art-source/decor/hand_unlit.py`, keys `<lit key>-unlit` in `placed-decor-tall`, `lightUnlitKey(id)` in `src/scenes/art.ts`. Shape pass NL4b (campfire logs, brazier back rims), seed frozen. Owner approved the night look and the unlit pictures, 2026-12-12.
- NL5, ruling 5: `onlyAtNight` is now true on all five lamps and lanterns and is read. `isLitNow(g, placed, mapId, darkOutdoors)` in `src/core/lights.ts` is the one rule: a lamp burns from dusk outdoors (`darkness > 0`, as the windows), always on a mine floor and indoors; the torch is always lit. `lightLayer` takes `darkOutdoors` and lists only lights that burn, `drawHalos` skips unlit lamps, and `farm-draw` draws `lightUnlitKey` with no flicker loop for an unlit light. `FarmScene.lampsOn()` is tracked each frame and the farm redraws when it flips at dusk.
- NL5, ruling 6: campfire, wood brazier and stone brazier are placed unlit. The Action key toggles `state.lit` (`toggleFire`, wired in `actOn`, lines "You light the campfire." and "You put out the campfire."); Use still lifts, and a lifted fire goes back down unlit. Saves from before NL5 with a placed campfire or brazier now load unlit.
- NL5 halo check: `HALO_HEADS` offsets for the three lanterns fixed from the real pictures (keepsake also needs a 3 px left shift, `dx`). Look sheet `art-source/build/review/nl5-lit-state.png`.
- Closed 2026-12-21: guests light and put out fires (see note 109, "Fires"). Follow-up: the shot script's day crop of the gourd lantern is hidden by the horse naming screen on day one.
- Left: the mine light numbers are placeholders for the owner's look (N5 built the per band light), colour tuning in game, the look script's horse screen.

## Built (N1, 2026-12-12)

- Ruling 4: `NIGHTFALL` is 19:00, 19:00, 18:00, 16:00 (fade start 18:00, 18:00, 17:00, 15:00);
  `nightDepth` eases to 1 at start plus 285 minutes, then holds flat. `darkness()` keeps its 90
  minute fade from the new start (audio, windows, lamps follow). Fishing keeps its own old
  night times (`FISH_NIGHTFALL`).
- Ruling 8: `NIGHT_MULT_RAIN` (0.18, 0.22, 0.32) replaces `NIGHT_MULT` while it rains outdoors.
- Ruling 9: `RAIN_CAST` in `clock.ts`, drawn outdoors only as two full-view layers under the dark: a
  multiply (the scales, with the small negative red and green offsets folded in at mid
  brightness) and an additive blue lift of 52. An approximation of scale and offset.
- N3 (2026-12-12): fixes from a lighting review. `isOutdoorMap(map, mapId)` in `src/core/blocking.ts` is the one outdoors rule: not `indoors`, not a mine floor, and either soil, `wild`, or a listed village or festival open map (`green`, `hedge`, `hedge-even`, `hearthwell`, `outpost`), because Tiled maps mark only the greenhouse `indoors`, so interiors carry no marker. `FarmScene.openAir` uses it for the night depth, colour, rain, the rain cast and `lampsOn()`, so the village and the wild maps get the farm's night, not the indoor violet. Lamps and lamp halos burn from `nightDepth >= LAMPS_ON_DEPTH` (0.1), not from the fade start (`lampsLit` in `clock.ts`). Window patches are scaled by `WINDOW_RAIN` (0.4) in rain. `poolStamp` is destroyed on each map setup; `lampsOn()` is read once per frame and lamp head offsets are cached per texture; `lampsWereOn` resets on a map change so the flip does not redraw twice. Tests: `tests/outdoors.test.ts`. Look: `scripts/playtest/n3-look.mjs`, `art-source/build/review/n3-village.png`. Follow-up: dirty-flag redraws for the light map; ambient audio still keys on `outdoorSoil`.
- N4 (2026-12-12): ruling 10. `clock.ts` gains `MUSIC_NIGHT_DEPTH` (0.5), `WINDOWS_LIT_DEPTH` (glow from 0.05 to full at 0.3), `PET_IN_DEPTH` (0.3) beside `LAMPS_ON_DEPTH` (0.1), and `depthMinute(season, depth)`, the first minute a depth is reached. `darkness()` and `DUSK_MINUTES` are removed. Audio (`chooseMusic`, `chooseAmbient`), `windowGlow` input (read in `FarmScene` from `nightDepth`, outdoors by `openAir`, so village maps get it too) and the pet (`farm-pet.ts`, in at `PET_IN_DEPTH`, arrival cut-off two hours before `depthMinute(season, PET_IN_DEPTH)`) use them. Crossing times, spring and summer / fall / winter: music 20:23 / 19:23 / 17:23; windows start 18:39 / 17:39 / 15:39, full 19:44 / 18:44 / 16:44; pet in 19:44 / 18:44 / 16:44. Tests: `tests/outdoors.test.ts`.
- N5 (2026-12-12): rulings 11 and 12. `src/core/minelight.ts` `mineLight(floor)` returns the band's
  `light` from `mine-bands.json`, or its `late` light on the band's floors 31 to 39, 71 to 79, 111 to
  119, as a multiply at full strength in `drawGlow` (`MINE_DEPTH` removed). Chosen: upper [0.35, 0.28,
  0.24], ice [0.80, 0.90, 1.0], lava [0.28, 0.12, 0.55]; late: shadow [0.08, 0.08, 0.10], castle
  [0.60, 0.70, 0.80] (no measurement, the ice light darkened, placeholder), crimson [0.38, 0.10,
  0.20]. `POOL_WARM` (250, 190, 116) in `clock.ts` colours the pool and the halo. Tests:
  `tests/minelight.test.ts`. Look: `scripts/playtest/n5-look.mjs`. Follow-up: no on-enter message hook
  was trivial to reuse, so no line shows on entering a shadow floor.

## Built (light map refill on change, 2026-12-21)

The N3 follow-up. `drawGlow` refills the light map only when the view origin, size, night colour,
map or list of lights (place, radius, worn) changes (`LightRedraw` in `src/core/lightredraw.ts`,
`tests/lightredraw.test.ts`). A new map, hiding the layer and a restored WebGL context force a
refill. Halos, window patches and the rain cast run each frame as before. No picture change: with
a lit lamp on the farm and on a mine floor, a frozen frame with the skip on and one with the refill
forced differ in 0 pixels, and standing still refills 0 times (`scripts/playtest/light-redraw-check.mjs`).

Fixed the same day: every pool was drawn at the size of the last light in the list, because one
image was resized per light while the texture reads it only when it renders. A torch beside a lamp
post shrank the lamp post's pool. The pools are now drawn with `stamp`, which keeps the scale with
each draw, so each light has the radius its data gives.

### Night in outdoor heart events (2026-12-31)

The owner: outdoor heart events get dark at night. `darkenStage` in `src/scenes/HeartEventScene.ts` now runs for every event on an outdoor map, not
only for live songs and tales. A live event is lit for the clock's hour. A replay is lit for the middle of the event's own window
(`replayMinutes`), and shows an ordinary day when it has none; one played from the debug menu is lit for the clock's hour, so any hour can be tried. Look script: `scripts/playtest/event-night-look.mjs`. A lamp someone
holds or sets down in an event casts no light of its own yet.

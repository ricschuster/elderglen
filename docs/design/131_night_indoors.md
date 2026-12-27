# 131 Night indoors: when and how dark rooms get

Status: settled with the owner on 2026-12-12 (rulings 1 to 4, all as Stardew). Builds on note 129
(night lights, outdoors) and note 130 (furniture lamps and hearths, F5). Per ADR 0002 this
follows how Stardew's rooms behave, measured as a black box from the owner's own game, not
its code or art.

## Why

Note 129 built the light map outdoors only. The house map draws no night layer, so the lamp
and hearth glows from note 130 F5 do not show indoors (note 130, Open). Rooms need a rule
for when they darken, how dark they get and what lights them.

## What Stardew does (measured 2026-12-12)

Claude drove the owner's game (winter, a well furnished farmhouse) and took a shot every 10
game minutes over two nights and one full day. Screenshots are in the git-ignored
`docs/reference/stardew/screenshots/night-indoors/` (`seq_*` night one, `day/day_*` the
day run, fixed camera). Measured on plain floor away from any light:

- **Timing (winter):** full day light to 15:00. An even fade from 15:10 to 17:00, ten
  minute steps. Flat from 17:10 to 02:00: no deepening through the night, unlike outdoors.
- **Depth:** at full night the floor keeps about a quarter of its day brightness, shifted
  hard to blue violet: red about 0.37 of day, green about 0.10, blue about 1.0 to 1.2.
- **Lamps:** a floor lamp switches itself on partway through the fade (16:00 here) and cannot
  be switched off (action and right click do nothing). Its pool is about 6 tiles across.
- **Fireplaces:** lit and put out by hand, burn day and night, pool shows as it darkens.
  Wall sconces give a small pool (about 2 tiles), as note 130 already says.
- **Windows:** by day they cast a soft light shaft into the room; at night they show dark
  with curtains and give no light.
- **One value per map:** every room of the house darkens together.

- **Outdoors the same season (a snowy winter day, `outdoor/out_*`, open ground away from
  lights):** the yard starts fading at 15:10 too, the same moment as the house, and reaches
  full dark about 20:00 (five hours), then holds flat to 02:00. Blue stays at day value while
  red and green fall almost to nothing. So the house and the yard start together; the house
  just gets there faster. The flat outdoor night after 20:00 differs from note 129 ruling 4
  (deepens to 02:00); it may be winter or the snow, and is recorded here only, not reopened.

- **Outdoors in every season (a later run the same day, `seasons/<season>/f_*`, open ground
  away from lights, one shot per about 10 game minutes from 06:30 to 02:00):** the fade
  starts about 18:00 in spring and summer, 17:00 in fall and 15:00 in winter (clear and snowy
  alike), takes about 4 hours 45 minutes, then holds flat to 02:00. Full dark is about 22:45
  in spring and summer, 21:45 in fall, 19:50 in winter. Our `NIGHTFALL` puts the start of the
  fade an hour later than Stardew in spring, summer and fall and two hours later in winter.
  Recorded here (SC-246); the owner then moved ours to Stardew's times and the flat night
  (note 129 ruling 4, changed 2026-12-12).

Not measured: indoors in seasons other than winter (assumed to start with outdoors, as in
winter), a rainy day.

## Owner rulings (2026-12-12)

1. **When: start with outdoors, a two hour fade, then flat (Stardew).** Rooms start fading
   when our outdoors does (an hour before the season's nightfall, `NIGHTFALL`; winter 15:00
   once note 129 ruling 4 is rebuilt, which matches the measured 15:10), reach full depth two
   hours later (winter 17:00), then hold flat to 02:00. First ruled as
   "the fade ends at nightfall"; changed the same day once the outdoor run showed Stardew's
   house and yard start fading together. Considered: the fade ending at nightfall; the outdoor
   curve to 02:00.
2. **Depth and colour: a quarter of day, blue violet (Stardew).** At full night a room keeps
   red, green and blue at about 0.37, 0.10 and 1.0 of day (multiply, placeholders, tuned in
   game). This is its own indoor colour, not the outdoor F wine lean of note 129. Considered:
   about half in the F colour; the full outdoor night.
3. **Lamps light themselves (Stardew).** Floor lamps and sconces come on as the room darkens
   and have no switch, as outdoor lamp posts (note 129 ruling 5). Hearths stay by hand (note
   130 F5). Considered: lamps switched by hand.
4. **Windows: a day shaft, dark at night (Stardew).** Each window casts a soft light patch on
   the floor by day and none at night. Considered: windows as pictures only.

## Build outline (after the rulings)

1. `darknessIndoors(season, minutes)` in `src/core/clock.ts`, beside `darkness()`: 0 until
   nightfall minus one hour (where `darkness()` starts), a straight rise to 1 two hours later,
   then 1. `NIGHT_MULT_INDOORS`
   (0.37, 0.10, 1.0).
2. The note 129 light map on interior maps, with the indoor value; the mines keep
   `MINE_DEPTH`.
3. Lamps and hearths from note 130 F5 feed the same light map (`isLitNow` indoors).
4. Window light (ruling 4): a soft day patch under each window piece and wall window, faded
   out by the same indoor value.

## Built (N1, 2026-12-12)

Items 1 to 3. `darknessIndoors()` and `NIGHT_MULT_INDOORS` are in `clock.ts`: first (0.37, 0.10, 1.0), since 2026-12-27
(0.52, 0.34, 0.88), lighter and less purple (note 148; the owner approved the lighter nights).
`drawGlow` draws the light map on interior maps (not mines, which keep `MINE_DEPTH` and the
outdoor colour) with the indoor depth and colour. `lampsOn()` stays true indoors: lamps always
burn and the dark map, which is hidden at depth 0, fades their pools in. Item 4 (window shafts)
is not built.

## Built (N2, 2026-12-12)

Item 4, and the lamp pools. The lamps did show in N1's code path; the N1 look script put its
`oil-lamp` pieces on tiles 2 to 14 of map `house`, but the tier 2 cottage floor starts about
row 12, so the pools sat off screen. `scripts/playtest/n2-look.mjs` places them beside the
player and lights a hearth, and both pools show at 21:00 winter. Window light:
`windowLight(season, minutes)` in `clock.ts` is `1 - darknessIndoors`. Each window furniture
piece (`kind: "window"`, `wall: true`) gets one additive image, a soft warm-pale gradient two
tiles deep and the window's width, under the standing things and above the floor. `drawGlow`
sets its alpha each frame and hides it at full indoor night. The house map has no window tiles
or property, so windows are furniture pieces only. The patch strength and colour are
placeholders. Look: `art-source/build/review/n2-indoors.png` (10:00 and 21:00 winter).

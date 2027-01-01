# 166 Windy days

Status: built 2026-12-31. The look is approved for spring and fall; no petals in summer and a louder wind built
2026-12-31, the wind not yet heard by the owner. Settled 2026-12-31 (owner: "windy days would be great ... Lets make
those happen").

## Why

The owner likes the trees swaying seldom on a normal day and wants lots of sway "when it's windy or stormy" (note 163). There was no windy weather.

## Design

1. **A new weather, `windy`,** in spring and fall only, on some of the days that would have been sunny: about one day in eight in spring,
   one in five in fall. Never on the first day of a season, on a festival day, in summer or in winter. The chance of rain and storms does not change.
2. **It is a dry day in every rule.** Whatever happens on a sunny day happens on a windy one too: villagers' routes, heart events,
   songs and tales, fish that want a dry sky, animals going out, shops, crops that need watering. It helps and harms nothing.
3. **Trees sway a lot:** as in a storm, with gusts coming more often than on other days. Weeds, tall grass and flowers lean with them.
   The wind blows one way all day, and trees, grass and what flies in the air agree on it.
4. **Things drift through the air** over every outdoor view: in spring pink and white petals, in fall brown, gold and red leaves. They fly
   with the wind, dip and lift, turn over as they go, and speed up in a gust. Few enough that the game stays easy to read: a
   scatter, never a curtain. Some land, lie a moment and fade. They belong to the world, not the camera, in whole pixels, under the night layer.
5. **Sound:** the wind that storms and winter have, softer than in a storm. The season's music and the birds go on.
6. **Told ahead:** its own icon in the clock panel, and a line of its own wherever tomorrow's weather is told, one for spring and one for fall.
7. **Debug menu:** a "Windy" button beside the others.
8. **Outdoor heart events** show it as they do rain and snow.
9. **Look only for light:** the day is as bright as a sunny one. No color cast.

Stardew has windy days in spring, with pink petals in the air, and in fall, and its sunny day heart events can happen on them (its saved wiki
pages). The chances, the pictures and the rules here are ours.

## Built

- The roll (`src/core/weather.ts`): a windy day is the top end of the one roll that decides rain, so no number is drawn
  more and rain and storms fall on the same days as before. `isFairDry` takes sunny and windy, and songs, the bridge
  scene, heart events and the light in the woods use it.
- The wind (`src/core/ambient.ts`): a `windy` crown row as the storm's, gusts with 2.5 to 7.5 s of calm (else 7 to 21 s),
  and one way a day (`windDir`). Other weathers sway as before.
- Petals and leaves: the maths and numbers in `src/core/drift.ts` (`DRIFT`, listed in `07_tuning_numbers.md`), drawn by
  `src/scenes/drift.ts` in the farm scene and in outdoor heart events. In summer (debug) and winter none fly. A gust pushes them on where the trees sway.
- Sound: the wind loop is level 2 on a windy day and 2.8 in a storm (`ambientLevels`). It was 0.5 and 0.8, about 25 dB
  under the music by file measurement, so it could not be heard. The winter and mountain wind stays at 1.
- Told ahead: `forecastWords` (bed, weather glass, road news), a morning report line, the icon `ui-weather-wind`.
- Trees sway on the farm and in the wild areas (note 163). In the village a windy day shows in what flies.
- The first petals and leaves (3 to 6 px, half as many) could hardly be seen, so they are now 4 to 8 px and twice as many.
- `node scripts/playtest/windy-look.mjs <dir>` takes the pictures. Cost on a headless desktop: the drift's own time is
  about 0.05 ms a frame. Not measured on the tablets.

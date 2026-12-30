# 157 The lantern box

Status: draft, 2026-12-30. Nothing is built. The owner chose the lantern box over a card or tile game at the inn. This note
replaces candidates 1 and 2 of note 11 and keeps its rules: cozy, optional, short, playable by touch, and losing costs nothing.

## Settled with the owner (2026-12-30)

- The small game at the inn is a **lantern box**: a dwarf made cabinet. A lamp inside throws moving shadows on a screen, and two
  levers work the hero. It is this world's arcade machine.
- **The Lamplighter** comes first. Carry a flame along a dark road, jump the gaps and light twelve lamps.
- **The Runaway Cart** comes later, as a second box. It is the cart ride of note 155, moved out of the mine.
- **Prize (Stardew):** finish a game and get that box as furniture, playable at home.
- **Any time the inn is open (Stardew).** No opponents, so hearts never change.

## Proposed, not settled

- **The box in the world.** Korvi, the smith dwarf who makes tools and lamps, built it. It stands in the inn's common room.
- **The road.** Twelve lamps, so twelve stretches of about 30 to 60 seconds each. Early stretches teach one thing at a time.
- **No enemies.** Only gaps, wind, rain, loose stones and moving platforms. It never says why the lamps went dark.
- **Leaving.** The box remembers the last lamp lit, for each player. Leaving is always allowed.
- **The clock** stands still while playing alone. With guests in the game it runs on, as it does for menus (to be checked).
- **Touch.** Left and right under one thumb, jump under the other. Large buttons, nothing timed tighter by touch than by keys.
- **Assist.** Follows the fishing assist idea (note 21): an easier setting with a longer jump and gentler wind, same prize.
- **Look.** Dark shadow figures on amber paper. Lit lamps are the only bright spots, and the picture warms as the road is lit.
- **Achievements.** The two arcade rows of note 38 point here: finishing the game, and finishing without the flame going out.
- **100 percent total.** Not counted (note 39).

## Build outline

1. Rules in `src/core/`, free of Phaser: movement, gaps, wind, lamps, saving. Unit tested, with a test that every stretch can be
   finished.
2. Levels as data in `src/content/`.
3. The scene, keys and touch, with plain shapes. The owner plays it for feel before any art.
4. Shadow art, the cabinet, sound and a tune.
5. The prize, achievements, wiki and guide text.

## Open

- What happens when the flame goes out.
- Which moves the hero has besides walking and jumping.
- What there is to do after the twelfth lamp.
- Sketch: `art-source/build/review/inn-game-1-lantern-box.png` (rough, not final art).

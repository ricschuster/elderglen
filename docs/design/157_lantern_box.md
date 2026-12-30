# 157 The lantern box

Status: draft, 2026-12-30. Nothing is built. The owner chose the lantern box over a card or tile game at the inn. This note
replaces candidates 1 and 2 of note 11 and keeps its rules: cozy, optional, short, playable by touch, and losing costs nothing.

## Settled with the owner (2026-12-30)

- The small game at the inn is a **lantern box**: a dwarf made cabinet. A lamp inside throws moving shadows on a screen, and a
  lever works the hero. It is this world's arcade machine.
- **The Lamplighter** comes first. Carry a flame along a dark road, jump the gaps and light twelve lamps.
- **The Runaway Cart** comes later, as a second box. It is the cart ride of note 155, moved out of the mine.
- **Prize (Stardew):** finish a game and get that box as furniture, playable at home.
- **Any time the inn is open (Stardew).** No opponents, so hearts never change.
- **Two modes (Stardew's cart game, as the owner knows it).** The **twelve lamps** start with 3 lives, and more can be won on the
  way. The **endless road** has one life: when the flame goes out, the game is over.
- **When all lives are gone** in the twelve lamps, you start again from the first lamp.
- **The hero runs alone; the player only jumps.** One button, held longer to jump further. No button to shelter the flame and no thrown light.
- **The endless road keeps score:** the villagers' best distances are there to beat.
- **A table game** (Full Field: fill a 3 by 3 field with crop tiles, count matching lines) stays an optional idea for later.

## Proposed, not settled

- **The box in the world.** Korvi, the smith dwarf who makes tools and lamps, built it. It stands in the inn's common room.
- **The road.** Twelve stretches of about 30 to 45 seconds, so a clean run takes 6 to 9 minutes. Short on purpose, because a lost
  run starts over. Early stretches teach one thing at a time. A lost life goes back to the last lamp lit.
- **No enemies.** Only gaps, loose stones, moving platforms, and wind that makes a jump longer or shorter. It never says why the lamps went dark.
- **More lives.** Lamp oil lies along the road, some of it hard to reach. Enough oil gives one more life.
- **Leaving.** Always allowed. The box remembers the lamps lit and the lives left, for each player.
- **The clock** stands still while playing alone. With guests in the game it runs on, as it does for menus (to be checked).
- **Touch.** Tap or hold anywhere on the screen to jump. Keys, mouse and gamepad use one button too.
- **Assist.** Follows the fishing assist idea (note 21): an easier setting with a slower run, gentler wind and 5 lives, same
  prize. It is what lets newcomers and younger players win, since a lost run starts over. The endless road has no easier
  setting, so its scores stay fair.
- **Look.** Dark shadow figures on amber paper. Lit lamps are the only bright spots, and the picture warms as the road is lit.
- **Achievements.** The two arcade rows of note 38 point here: lighting the twelve lamps, and doing it without losing a life.
- **100 percent total.** Not counted (note 39).

## Build outline

1. Rules in `src/core/`, free of Phaser: movement, gaps, wind, lamps, saving. Unit tested, with a test that every stretch can be
   finished.
2. Levels as data in `src/content/`.
3. The scene, keys and touch, with plain shapes. The owner plays it for feel before any art.
4. Shadow art, the cabinet, sound and a tune.
5. The prize, achievements, wiki and guide text.

## Open

- The owner's look at the proposed list above.
- Numbers (speed, jump, oil for a life, villagers' distances): tuned once the plain version can be played.
- Sketch: `art-source/build/review/inn-game-1-lantern-box.png` (rough, not final art).

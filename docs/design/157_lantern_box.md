# 157 The lantern box

Status: design settled, 2026-12-30. Only a standalone prototype of The Lamplighter is built
(`npm run proto:lamplighter`, `scripts/prototypes/lamplighter/`). The owner chose the lantern box over a card or tile game at the inn. This note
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

Approved by the owner from the proposed list (2026-12-30):

- **The box in the world.** Korvi, the smith dwarf who makes tools and lamps, built it. It stands in the inn's common room.
- **The road.** Twelve stretches of about 30 to 45 seconds, so a clean run takes 6 to 9 minutes. Short on purpose, because a lost
  run starts over. Early stretches teach one thing at a time. A lost life goes back to the last lamp lit.
- **No enemies.** Only gaps, loose stones, moving platforms, and wind that makes a jump longer or shorter. It never says why the lamps went dark.
- **More lives.** Lamp oil lies along the road, some of it hard to reach. Enough oil gives one more life.
- **Leaving.** Always allowed. The box remembers the lamps lit and the lives left, for each player.
- **Touch.** Tap or hold anywhere on the screen to jump. Keys, mouse and gamepad use one button too.
- **Assist.** Follows the fishing assist idea (note 21): an easier setting with a slower run, gentler wind and 5 lives, same
  prize. It is what lets newcomers and younger players win, since a lost run starts over. The endless road has no easier
  setting, so its scores stay fair.
- **Look.** Dark shadow figures on amber paper. Lit lamps are the only bright spots, and the picture warms as the road is lit.
- **Achievements.** The two arcade rows of note 38 point here: lighting the twelve lamps, and doing it without losing a life.
- **100 percent total.** Not counted (note 39).

## Added after the Stardew cart game (2026-12-30)

- **Four parts of three lamps.** Lighting lamp 3, 6 or 9 fills lives up to at least 3 (5 on the easier setting) and never
  lowers them. No lives left still means starting from the first lamp.
- **Moths of light.** Each part hides three, reachable but harder. All three give one more life when the part ends, after
  the refill. A moth counts once per run.
- **Each part has its own look and main idea** (our own): the low road (gaps and steps), the old stones (stones and cracked
  ground), the windy ridge (moving boards and wind), the high road (all of it).
- **Endless score.** One number: paces, plus a little for oil and more for moths. It is what the villagers' board compares.
- **The box arrives by mail** the day after winning. Nothing to build yet.

## Prototype round two (2026-12-30)

Changes after the owner first played it. Owner: it plays well and may be a bit too easy; the tuning panel had too many
options; what moths are for was not clear.

- **Moths explain themselves.** Three moth marks for the part fill in as they are caught, a line at the first catch, a count at
  the end of the part, and one line each for oil and moths on the menu. The endless road shows their points.
- **Lives are unmistakable:** a flame and a number in a fixed place, -1 and +1 shown, and the oil flask empties into a new flame.
- **Pace** (Calm, Normal, Brisk, Fast) replaces the sliders, which need `?dev` in the address. It speeds up the whole game,
  so jumps keep their length. A trial aid, apart from the easier setting; endless bests are kept per pace.
- **Normal pace (settled by the owner, 2026-12-30).** The first round's speed was too slow. Normal is 1.12 times it, Calm is
  the first speed, Brisk 1.25 and Fast 1.4 times. The easier setting runs at about the first speed.
- **A rising twelve.** Stretches ask more, evenly, up to the twelfth.
- **A run summary** at the end: stretch reached, lives lost and where, moths found.
- **Debug screen** (prototype only): any stretch or the endless road, with or without losing lives, N and B for next and back.
  It never touches the saved run or bests.

## To be checked

- **The clock** stands still while playing alone. With guests in the game it runs on, as it does for menus (to be checked).

## Build outline

1. Rules in `src/core/`, free of Phaser: movement, gaps, wind, lamps, saving. Unit tested, with a test that every stretch can be
   finished.
2. Levels as data in `src/content/`.
3. The scene, keys and touch, with plain shapes. The owner plays it for feel before any art.
4. Shadow art, the cabinet, sound and a tune.
5. The prize, achievements, wiki and guide text.

## Open

- Numbers (speed, jump, oil for a life, villagers' distances): tuned once the plain version can be played.
- Sketch: `art-source/build/review/inn-game-1-lantern-box.png` (rough, not final art).

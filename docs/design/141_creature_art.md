# 141: Creature art

Status: settled 2026-12-20f (owner). Build follows the owner's Stardew screenshots.

The mine and woods creatures get their final art (note 115 item 6). Today the sheet
`art/creatures/creatures.png` holds 16 still 16 by 16 placeholders; the three rare creatures
have none and show the generic blob with a gold tint. Motion is code only: the wind up swells
and blinks orange, a hit flashes white (`src/scenes/farm-combat.ts`, `drawCreature`). Rules and
behaviour stay as built (note 22); this note is the look only.

## Rulings (owner, 2026-12-20f)

1. **Look per band (Stardew, from memory, SC-257).** Each band's creatures are drawn in its
   rock colours, so they belong to the floor: the Upper Galleries brown, stone and moss, the
   Cold Deeps blue, frost and pale ice, the Ember Deeps red, char and glow. The three Gloops
   keep their green, blue and red. The burrmouse (secret woods) takes woodland browns. Drawn
   in the version 10 palette, top left light, dark outline per part (note 115 drawing rules).
2. **Own heights (Stardew, from memory, SC-257).** The Old Digger (an old miner skeleton) is
   person height in a 16 by 32 cell, like the machines. Every other creature stays 16 by 16.
   The health bar and the hit box follow the drawn height.
3. **Four directions for the walkers (Stardew, from memory, SC-257).** A creature that walks
   on legs turns four ways: down, up and right drawn, left mirrored from right. Four frames a
   facing. Creatures that do not walk (the Gloops hop and squash, moths and the bat flap) do
   not turn: one loop of four frames, mirrored to face the player's side. The wind up swell,
   the orange blink and the white hit flash stay in code. The sleeping rock crab gets one
   extra frame, tucked in like a rock, in place of today's fade.
4. **Rares are own recolours.** Golden Gloop (from the Gloop), Glimmer Nibbler (from the
   Frostnibbler) and Ember Lantern (from the Lanternmoth) are hand recoloured copies of their
   base frames with gold or glow details and a sparkle. The code gold tint goes.

## The set

| Band | Turns four ways (12 drawn frames) | Loop, no turn (4 frames) |
| --- | --- | --- |
| Upper Galleries | Pebbleback, Rock Crab (+ sleep frame), Mossbeetle | Dustmoth, Gloop |
| Cold Deeps | Frostnibbler, Icicle Hopper, Nabbler | Cave Bat, Blue Gloop |
| Ember Deeps | Cinder Pup, Old Digger (16x32) | Lanternmoth, Ember Gloop |
| Secret woods | Burrmouse | |
| Rares (recolours) | Glimmer Nibbler | Golden Gloop, Ember Lantern |

About 150 frames. The generic blob stays as the fallback for a kind with no picture.

## Steps

- **C0 references.** The owner's Stardew screenshots of the mine monsters, a few per depth,
  each from more than one side where it walks (art references first). List below.
- **C1 to C4, one band a package** (Upper Galleries, Cold Deeps, Ember Deeps, then the
  burrmouse and the three rares): shape pass, an independent reviewer, fixes, hand placed
  marks round, review images with the ground shadow and a human beside them for size, walk
  GIFs. Each band is checked against the approved mine floor art for that band.
- **C5 hook-up.** Sheet with frames per creature, facing from the move, the loop from the
  creature's speed, the Old Digger's tall cell, the rare tint and the sleep fade removed.
  Playtest a floor in each band.

## Screenshots wanted (C0)

In the Stardew mines, a few per depth, 3x zoom, the creature walking if it walks:

- Floors 1 to 39: green slime, bug or grub, rock crab, bat, cave fly.
- Floors 40 to 79: frost jelly, frost bat, dust sprite, skeleton (several sides).
- Floors 80 to 119: red sludge, lava bat, lava crab, metal head.

Saved in the git-ignored `docs/reference/stardew/screenshots/creatures/`. Study only: shapes,
size against the farmer, frame count; never sample pixels (ADR 0002).

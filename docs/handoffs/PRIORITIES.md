# Priority list

The single live copy. Read it at the start of each session, show the owner both lists, and
ask what to take. Update it in the session's last pull request.

Keep this file under about 8 KB. One or two lines per item, with a pointer to the note or
issue for detail. Move finished items to `PRIORITIES_ARCHIVE.md` in the same pull request. No
session log here; the handoffs hold that.

## NOW: build work (order set by the owner, 2026-12-29)

Top to bottom; the first open item is the next task.

1. **The full playtest run** (note 143, F3), overnight. Never done yet. Script: `playtest-out/overnight/run.sh` (local only).

2. **Portraits** (note 15, decision 1): Claude draws all 30 first, 64 by 64, from the word sheets in `docs/portrait-sheets/`,
   shop keepers first. The owner's pencil drawings replace them as they come. Place in the order: the owner's call.

3. **56 pieces of furniture without art** show as plain coloured squares: the workbench, five catalogs, festival and market
   pieces, keepsakes and 30 villager tokens. Place in the order: the owner's call.

## With the owner: looks and play

In this order. Nothing here blocks the build work above.

1. **Berry bushes** (note 152) and the **tool pictures** (#1194), both built 2026-12-29. Debug stages `berries-hearthwell` and
   `berries-forest`; pictures `berry-bushes.png`, `berry-ingame-*.png` and `tool-grades-*.png` in `art-source/build/review/`.
   Also the **winter track and drifts** (note 147, R7): `winter-night-track.png` and `winter-drifts.png`, before and after.
   And the **fish pond** (#950, note 93): `fish-pond-game.png`, `fish-pond-fish-moving.gif`; and **one shop screen** for every
   counter (note 153): `shop-one-*.png`, `shop-two-*.png`, `shop-three-*.png`; the greetings are in `shop-keepers.json`.
2. **Play comments, round two** (note 150): all 25 built or answered. List in handoff `2026-12-28b.md`.
3. **`docs/play-checklist.md` from section 3 on** (#951). It covers most of what was built since the last play: ponds, mines,
   hall, hearts, festivals, marriage and the ending. Playing it through is the exit test of M3, M3b and M3c.
   What scripts have already checked is in `PLAYCHECKS.md`.
4. **The wild areas' art** (note 147, list in `archive/2026-12-26.md`) and the **tree sway** (#1183, redone 2026-12-25).
5. **The story film**, The Twelfth Lamp (note 151, #1215): the look and the sound.
6. **Rooms not yet seen in game:** Brimmer houses, healer, library, Outpost, steward (note 136) and the other
   interiors (note 142, list in note 143). Also the farm herd (note 140), young fruit trees, and nights in rain and in the mines (note 129).
7. **By ear:** the sounds and music (note 107, `/audio.html`; steps and new sounds of note 150, comment 13).
8. **On the tablet:** the control schemes (note 27, SC-188) and touch.
9. **With two players:** a first hands-on game (notes 53, 108 to 112), when M4 resumes.

## Milestone order (ADR 0020)

M3, M3b and M3c are built and wait on the owner's play (list above, item 2). Then M4 multiplayer (paused until
then: #973, #1161, #1193), M3d polish (started early), M5 and M6. Table: `docs/design/03_milestones.md`.

## Later

Other open items, parked work and leftovers are in `PRIORITIES_LATER.md` (not read at start).

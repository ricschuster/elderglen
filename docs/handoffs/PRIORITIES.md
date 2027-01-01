# Priority list

The single live copy. Read it at the start of each session, show the owner both lists, and
ask what to take. Update it in the session's last pull request.

Keep this file under about 8 KB. One or two lines per item, with a pointer to the note or
issue for detail. Move finished items to `PRIORITIES_ARCHIVE.md` in the same pull request. No
session log here; the handoffs hold that.

## NOW: build work (order set by the owner, 2026-12-29)

1. **Hats and clothes as backpack items, with a dresser** (note 169): the rules are built on the local branch
   `worktree-agent-a77052a3115810be6`, not merged. Left: Pack slots, dresser screen, debug menu, guests. Steps in handoff `2027-01-01.md`.
2. **Art for hats, shirts and trousers** (note 170): seven of 79 drawn, style approved. First a look at hat sizes with the owner, then two
   fixes, the independent review, the rest, and putting them in the game. Skirts become pieces for the trousers slot.
3. **Used lures are kept** with their casts left (note 168). Small.
4. **Two playtest failures, also on older code:** an empty goal line in the hall and village (`ways`), and a tap on the store keeper's head that
   does not open the shop (`new-player-3s`). Find out whether it is the game or the script.
5. **Pencil portraits, as they come** (note 15): 24 people still show Claude's version. Scan, draw, match the walking figure.

What is not built yet is in `PRIORITIES_LATER.md`.

## With the owner: looks and play

In this order. Nothing here blocks the build work above.

1. **Fishing without a panel** (note 168, built 2027-01-01): one cast per round, bait and lures on the rod in the Pack. Judge: is it
   clear what to press, and is there still too much on the screen? Sheets: `art-source/build/review/fishing-1.png`, `fishing-pack.png`.
   Then the rest of **the visual screens** (note 167): achievements and special items, sewing and dye, furnace, chest, bin, shops,
   carpenter, morning report. Also new: what rings and boots do, in words, and the Farming icon.
2. **Play comments, round two** (note 150): all 25 built or answered. List in handoff `2026-12-28b.md`.
3. **`docs/play-checklist.md` from section 3 on** (#951). It covers most of what was built since the last play: ponds, mines,
   hall, hearts, festivals, marriage and the ending. Playing it through is the exit test of M3, M3b and M3c.
   What scripts have already checked is in `PLAYCHECKS.md`.
4. **Choppable thick woods** (note 165): Forest, Mountain, delta. Not looked at yet. Judge: does the ground open up well as you chop in,
   and is it clear which outer trees stay?
5. **By ear:** the sounds and music (note 107, `/audio.html`; steps and new sounds of note 150, comment 13).
6. **On the tablet:** the control schemes (note 27, SC-188), touch, and the speed of the falling rain and snow (notes 161, 162).
7. **With two players:** a first hands-on game (notes 53, 108 to 112), when M4 resumes.

## Milestone order (ADR 0020)

M3, M3b and M3c are built and wait on the owner's play (list above, item 3). Then M4 multiplayer (paused until
then: #973, #1161, #1193), M3d polish (started early), M5 and M6. Table: `docs/design/03_milestones.md`.

## Later

Other open items, parked work and leftovers are in `PRIORITIES_LATER.md` (not read at start).

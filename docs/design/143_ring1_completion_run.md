# 143 Ring 1 completion run

Status: blocks A to E built by 2026-12-23. F, the proof, closed 2026-12-29. Left: the owner's looks. Running from 2026-12-22. This note carries the state of the run, so a fresh session or a
shortened context can go on from it. Tick the list as packages land.

## Owner rulings (2026-12-22)

1. **Order:** the leftover interiors (note 142) first, then the rest of ring 1.
2. **Finish line:** the systems (M3b), the story and the ending (M3c) work, and ring 1 plays from day
   1 to its end. Polish (M3d) stays for later, except the heart event text (ruling 6).
3. **Multiplayer (M4) is left out.** The existing code and tests keep passing (ADR 0020).
4. **Design decisions are Claude's** for this run. Each is written in its note with what was considered.
5. **Lore:** deep and old, in the spirit of The Lord of the Rings, and our own (ADRs 0002 and 0003):
   the lost kingdom, the old road, its kings, songs and ruins, the long watch. **Surt stays unnamed in
   ring 1**, so note 09 holds; old texts have a gap where a name was scratched out. It reaches the
   player four ways: found library books, songs and tales, ruins and inscriptions, main story scenes.
6. **All 90 heart events at 4, 8 and 10 hearts get real written scenes** (#950), from the voice sheets.
7. **Art:** an independent reviewer agent approves; the owner looks later. Nothing waits. Pictures go in
   the list below, marked as not yet approved by the owner.
8. **Pull requests:** one per finished block, with auto-merge. **Playtests are allowed**, heavy ones one
   at a time (the machine has frozen under load).
9. **Agents:** at most three at once. Opus writes the lore, story and scenes; Sonnet builds.

**Paused and resumed (owner, 2026-12-22):** the run stopped after the first pull request (#1186) and goes on since
18:10 the same day.

## Blocks

- [x] **A, interiors:** mine hall review and hand round; maps of Maren's room, the tower and the tent;
      their art; elf house; greenhouse and farm cave; barn and coop lantern; forge light.
  - [x] Mine hall (N3f, passed by review), forge light, the three maps (N3e, N4a, N6a).
  - [x] Tower: drawn (N4b), passed by review (N4c).
  - [x] Maren's room (N3g), the tent (N6b) and the elf house (N5a): drawn, passed by review (N8).
  - [x] Greenhouse, farm cave, barn and coop lanterns: drawn (N7a), passed by review (N7b).
- [x] **B, lore and story design:** the history, the books, songs, inscriptions and room scenes. Written and
      read through 2026-12-22 (note 144).
- [x] **C, story build:** note 113 (#1024), the bridge scene and letter (#603), the lore systems, the
      summit scene's lines (#196). Packages:
  - [x] C1 found pages, the page shelf, inscriptions.
  - [x] C2 the doorstop and the six hall room scenes.
  - [x] C3 the bridge scene, the letter, Aldreth's trail and stage 3 visit. Played by `ending.mjs`.
  - [x] C4 the stew quest, its recipe, Rosmarin's ring shop with the beach ring. Played by `stew.mjs`.
  - [x] C5 songs, tales, the summit lines and the small data edits of note 144 section 9. Played by `songs.mjs`.
- [x] **D, heart events:** all 150 scenes (#950). The 2 and 6 heart scenes are placeholder text too, so they
      are written with the 90. Five batches of six people, voices in note 145.
  - [x] D1 Rosmarin, Rundahl, Dilly, Korvi, Marl, Maren, and the voice sheet for all 30.
  - [x] D2 Odette, Dorrie, Fitch, Alder, Bramwell, Hattie.
  - [x] D3 Podge, Pim, Aurelle, Dunmar, Tilda, Rufus. Played both ways and swept on current code.
  - [x] D4 Wren, Cuthbert, Cordelia, Barnaby, Linnet, Thistle. Played both ways on current code.
  - [x] D5 Hester, Walter, Toby, Rushie, Thalwen, Aldreth. All 30 scenes swept, both answers.
  - [x] D6 the placeholder text everywhere else: spouse, children, letters, courtship, ledger, feast.
  - [x] D7 everyday talk and gift lines in each villager's own voice (they were one shared line for all).
  - [x] D8 the villagers stand at the wedding.
  - [x] D9 names and descriptions for the 60 heart gifts. Their pictures: block A1.
- [x] **E, systems left in M3b:** #951 (`docs/play-checklist.md`), open bugs #1142 and #1124. Last Seat numbers (#181) are settled in note
      16; the festivals (#876) are all built and only need their playtests in block F.
  - [x] E1 the double bed at the first upgrade, #1142 and the broken playtest scripts. Played by `bed.mjs`,
        `restart-day.mjs` and `touch.mjs`; #1142 was already fixed (#1153). The tablet script
        `wedding-morning.mjs` was not run.
- [x] **A1, story art:** the bridge and its props, ten carvings, hall scene props, stew icon and fairy ring, heart event
      props, emotes and the 60 heart gifts. An independent reviewer passed all of it (2026-12-23) and the climbing tree,
      tide strip, barge and gifts were seen in the game. The owner has not looked yet. Matters of taste the reviewer
      left for the owner: the climbing tree's limbs are nearly mirrored, its sitters look more like standing, and
      Thistle's blotter looks a little like a boat.
- [x] **F, proof:** every playtest script, the bundle and event sweeps, the long expert run, and a run
      from day 1 to the ending.
  - [x] F1 the simulation finishes the Last Seat and reaches the ending from day 1; `finish.mjs` plays the last days in the
        game from its save.
  - [x] F2 `sweep.mjs`: all nine festivals with both variants, 11 of 11, and the 150 heart events (2026-12-23).
  - [x] F3 (2026-12-29) a smaller run than `all.mjs`, chosen by the owner: `sweep.mjs` (311 of 311) and the 20 system checks
        nearest to what changed since 2026-12-23. 18 of the 20 passed at once. `menu-fit` found the hall page's hint on the
        frame (fixed); `touch` looked for a button the hall page no longer has (script fixed). The other scripts of
        `all.mjs` were not run.

## Decisions made in the run

- **First house upgrade (#1124):** it places a real double bed piece that can be slept in; the drawn
  double bed of the map goes. Considered: only a sleep mark on the drawn bed.
- **Barn and coop at night:** one hanging lantern in each. Considered: no light (Stardew, from memory,
  not checked).

- **The Last Seat scene is always the last of the six.** It waits for any other room scene, and the
  bridge's sunny day counts from it. Considered: playing it at once at the last hand-in (the doorstop
  would be gone from scenes that use it).
- **Rushie is she** (note 80). "His" in note 142 is a slip.

## The 60 heart gifts

Drawn 2026-12-23 (`art-source/gifts/`). The keepsakes are cells of `placed-furniture.png`, the ribbon icons are
`items-ribbons`, and a worn ribbon recolours the band of the straw hat (`src/scenes/art-ribbons.ts`). The words each
picture was drawn from are in this file's history (pull request 1187).

## Pictures for the owner (drawn, not approved by the owner)

In `art-source/build/review/`: `n1e-fisher-ingame.png`, `n2f-farm-ingame.png`, `n2g-incubator.png`,
`n1-farmstead-ingame.png`, `n3-forge-ingame.png`, `n3f-ingame.png` (mine hall, forge at night),
`n4c-tower-ingame.png`, `n8-ingame.png` (Maren's room, the tent, the elf house),
`n7b-ingame.png` (greenhouse, farm cave, barn and coop at night). Story art: `a1-bridge-ingame.png`,
`a1-carvings-ingame.png`, `a1-stew.png`, `a1-heart.png`,
`a1-heart-ingame.png`, `a1-hall.png`, `gifts-keepsakes.png`, `gifts-ribbons.png`, `gifts-ingame.png`.

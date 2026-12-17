# Design priority list

The single live copy. Read it at the start of each session, show the owner the open
items and the layout track, and ask which to take. Update it in the handoff pull request.

Keep this file under about 8 KB. One or two lines per item, with a pointer to the note
or issue for detail. Move finished items and built-status detail to
`PRIORITIES_ARCHIVE.md` in the same pull request. Do not keep a session log here; the
handoffs hold that. Full history to 2026-11-11 is in the archive.

## FOCUS NOW: biggest payoff art (owner, 2026-12-04)

The owner, 2026-12-04: the season polish went too far into the weeds. Next sessions are
**builds only, biggest payoff first**, top to bottom.

0. **Screen polish (note 125):** steps 1 to 6, cottage tiers, key frame 1 and the farm wood
   margin built and approved 2026-12-05 to 07. Every place's build starts from an approved key frame.
1. **Sheet pipeline: built 2026-12-04** (#1055). Next step: the land (note 115 step 3) with the map art.
2. **Player and villagers on the note 15 bodies: built 2026-12-04 and 05b** (#1056). Left the
   owner's look and edits to `src/content/villager-looks.json`.
2b. **New game screen** (owner, 2026-12-04; notes 121, 122): one screen with name, farm,
    look, pet and farm type. **Built 2026-12-04 to 2026-12-05m:** ten bodies, the creator
    screen, the pet, 30 hairstyles, eyes, face items and facial hair, all shape passed (built
    detail in `PRIORITIES_ARCHIVE.md`). Left, in order: garments (part list to design first),
    the creator pickers, mirror and guest variant, the lines package (ruling 13), creator
    follow-ups, the owner's look at the creator and the pets.
3. **Crops: built 2026-12-05d** (note 123). Left the owner's look.
4. **UI: built 2026-12-05f to m** (note 124). Left the owner's look.
5. **The village map in the new art.** Pictures in game, ground, roads as the mock, winter
   track and meandering rivers built and approved 2026-12-07 (notes 127, 128; handoff
   2026-12-07). **RV6 bank wiggle, walkers' nearer Mountain exit (W1) and the hall wing fade
   (F1) built 2026-12-07b.** **Farm home settled 2026-12-12:** the cottage as Oriel's house,
   two floors on one map (note 85), inside follows the outside (note 41 rulings); its
   interior art waits for the furniture talk.
5b. **Interiors next (owner, 2026-12-13c), in this order:** (1) the farm house inside: the
    shell art (cob walls, beams, flagstone floor, hearth; note 41 ruling 3, note 85 plan) and how
    wallpaper and flooring sit on it; (2) the village interiors on the shared shells (note 58),
    by people style, from the checked layouts (note 86); (3) the furniture stands drawn as part of
    each shop's interior. Note 133 (2026-12-13): 3 row top walls, wallpaper covers the whole
    wall, warm near-black outside. Farm house done (notes 133 to 135). Village interiors: note 136, V0 to V3 and H1 to H5 built and approved 2026-12-14b to d (detail in the note and `PRIORITIES_ARCHIVE.md`). Brimmer houses built and approved 2026-12-14e to 15d (archive); left the owner's look in the houses. **V4 healer (elf) and V5 library (dwarf):** in game 2026-12-15f; left the owner's look in game (`v4e-healer-game.png`, `v5e-library-game.png`). **L1 built-in lamp light:** built 2026-12-15e. **V6 kingdom stone (2026-12-16):** Outpost post room and steward's rooms key frames approved, both in game 2026-12-16b (V6k1 to V6m); left the owner's look in game (`v6k2-outpost-game.png`, `v6l-steward-game.png`); **Hall (2026-12-16d):** T plan map built (V6o1); restored (V6q) and ruined (V6r) key frames approved; **in game 2026-12-17 (V6s1 to V6s3):** baked region pictures per room state, collision per state, wash and plaque marks; owner's look passed 2026-12-17c. Wall top corner holes fixed and farm house windows built in (note 135 addendum) 2026-12-17c; left the owner's look at the windows.
6. **Item icons by the new drawing rules (note 115).** Icons, machines, decor, fruit trees,
   young stages and all five furniture sets done and approved by 2026-12-13 (detail in
   `PRIORITIES_ARCHIVE.md`). Left: the owner's look at the in-game young trees; fruit tree sway;
   the potted fern leaflets; then creatures (16), ponds (2). **Sellers (note 132):** S1, S2 and
   S1b built (corners sell their own core set, ruling 5); the stands (S3) are drawn in item 5b.
7. **Map change speed (note 128):** built 2026-12-07; open: garbage collection from the full
   map float arrays.
8. **Night lights look: built 2026-12-12** (note 129, approved). **Night indoors build, outdoor curve retune, rain colours, mine light per band built 2026-12-12h** (note 131, rulings 10 to 12). Left: the owner's look in game, indoor look with the cottage art, window and lamp night pictures, dirty-flag light map redraw, guests lighting fires, the castle sub-band light.
Next: the owner's look at the house windows (handoff 2026-12-17c); creatures and ponds (item 6) after. Owner's looks waiting: night out and indoors, rain, mines (2026-12-12h). The season polish is parked in `PRIORITIES_LATER.md`. Every generated picture still gets a shape pass (`docs/agent-workflow.md`).

## NOW: finish M3b (agreed 2026-11-12)

The exit test is "bundles 1 to 26 can be filled". Work this list top to bottom; the first
open item is the next task. Issues are in the M3b GitHub milestone. Update this list in
every handoff pull request. Do not start items from the sections below until it is done,
unless the owner says so.

Decided 2026-11-12: the Last Seat opens after ALL other bundles (built). #876 and #879
stay in M3b (#879 closed 2026-11-12). Guests' Board +500 friendship (built), up to five heart events a person.

Decisions and built detail for sessions 7 to 10 (2026-11-12) are in `PRIORITIES_ARCHIVE.md`.

Open, top to bottom:

1. **#876 festivals** (note 82, 14): walk and joining built for the green, hedge and six in-place festivals; the **Night Market built 2026-11-16** (stalls, hats, crowd, pier, market fish, float, hot drink; all placeholder art and lines). The Feast is held in place, so it has no exit tiles (closed 2026-11-18). The Feast gift exchange and lantern are built (note 105); left multiplayer counts (M4) and the owner's play.
2. **Save split** (note 52, built 2026-11-16; desktop browser check 2026-11-18 passed, `playtest/save.mjs`, takeover race fixed): emulator check 2026-11-18 (handoff 2026-11-18e): debug menu and Pack tab worn slots work by touch; `persist()` returns false on the emulator WebView (real tablet unknown). Tablets 2026-11-19: `persist()` false on both. Left: the owner's look.
3. **Gallery** (note 104, 94 items after High gem B was removed 2026-11-18; the museum order is built): left the owner's look, display case, librarian lines (M3d). The 60-donation key opens a new hidden area, its own note, M3d or later.
4. **Built to shell level 2026-11-16, left the owner's look:** control schemes (note 27; 1, 4 and 9 are real, SC-188), marriage (note 12; SC-201 to 203), chests and tools (notes 34, 49, 101 to 103), sim (55 of 100 finished by day 112, no drift).
5. **#951: play M3b end to end** (live checklist `docs/handoffs/PLAYCHECKS.md`, run with `/playcheck <area>`; stage jumper, note 42). Done headless 2026-11-21: Marriage, Festivals, Mines and combat, Fishing, Bundles (30 of 30), Places and other systems (handoff 2026-11-21f), Heart events (150 of 150 on the real-map build, 2026-11-22, under the sweep cap; step 5 journal replay built, #1003 closed 2026-12-04; #1002 proof moves built 2026-11-23). Saves and device passed on the SM-T500 and the spouse-at-night probe passed (handoff 2026-11-21i). Farm ponds by hand passed 2026-11-22 (patch keys and stages `farm-pond-product`, `farm-pond-quest`). Tablet checks are text first (`scripts/playtest/probe.mjs`).

**Built, waiting on the owner's play or look** (detail moved to `PRIORITIES_ARCHIVE.md`
2026-12-04): M4 two-player play (notes 53, 108 to 112), marriage and the wedding (#991 built, #992
beds), audio (note 107: listen at `/audio.html`, swap tracks), the 2026-11-23 build
(energy, level 10 professions, Hearthsilver, beds, slayer shop, gilded creatures), the
layout page (slices 1 to 5). Open alongside: the wiki text (#910, note 100), SC-188, the
hosting spike (#948), note 113 (#1024), the sim (#181: the hall never finishes, note 16).
Decisions from 2026-11-18 (shrine, Diamonds, Feast caps, two-player wedding) are in notes
12, 53 and the archive. The parked M4 and spouse build list is in `PRIORITIES_LATER.md`.

## Milestone order (ADR 0012)

M3 (close out: the owner's play), M3b ring 1 systems, M4 multiplayer, M3c story and
ending, M3d polish, then M5 and M6. Map areas (notes 71 to 78) are M3b.

## After M3b

Other open items, the layout and tiles track (note 81) and leftovers are in
`PRIORITIES_LATER.md` (not read at start).

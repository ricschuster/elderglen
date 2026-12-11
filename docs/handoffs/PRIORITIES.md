# Design priority list

The single live copy. Read it at the start of each session, show the owner the open
items and the layout track, and ask which to take. Update it in the handoff pull request.

Keep this file under about 8 KB. One or two lines per item, with a pointer to the note
or issue for detail. Move finished items and built-status detail to
`PRIORITIES_ARCHIVE.md` in the same pull request. Do not keep a session log here; the
handoffs hold that. Full history to 2026-11-11 is in the archive.

## FOCUS NOW: biggest payoff art (owner, 2026-12-04)

The owner, 2026-12-04: the season polish went too far into the weeds. Next sessions are
**builds only, biggest payoff first**, top to bottom. Today the farm has the version 10 art;
people are 16 by 16 with one frame, and items, crops, UI and every other map are the old
painted placeholders (note 115 counts). The sheet pipeline (note 115) is not built.

0. **Screen polish first (note 125, owner 2026-12-05):** the gap to Stardew is the whole
   screen (value range, ground shapes, shadows, detail), not single pieces. Colour version 3
   (earthy, rich shade), key frame 1 (farm yard) approved. Build order in note 125: colour
   ramps, ground shapes, shadows, woods floor, detail clumps, tree masses; then the whole
   number default zoom. Every place's build starts from an approved key frame.
   Steps 1 to 6, the cottage tiers and key frame 1 built 2026-12-05i to m (detail in the
   archive); **tiers and key frame 1 lights approved 2026-12-06** (CH1 chimney fix built).
   **Farm wood margin 2 to 3 trees deep: built and approved 2026-12-07 (K6b).**
1. **Sheet pipeline: built 2026-12-04** (#1055, handoff 2026-12-04d): 963 keys seeded into
   20 sheets under `art/`, their painters deleted. Next pipeline step is the land (note 115
   step 3) when the map art comes up.
2. **The player on the note 15 body: built 2026-12-04** (#1056): layered 16 by 32 sheets in
   `art/people/`, four facings, walk, hat on the body. Owner approved the look 2026-12-04;
   the walk was loosened (package 2c) and a diagonal walk shows the side view. **Villagers on
   the shared bodies built 2026-12-05b** (rulings 19, 20: child bodies, colours until garments);
   left the owner's look and edits to `src/content/villager-looks.json`.
2b. **New game screen** (owner, 2026-12-04; notes 121, 122): one screen with name, farm,
    look, pet and farm type. **Built 2026-12-04 to 2026-12-05m:** ten bodies, the creator
    screen, the pet, 30 hairstyles, eyes, face items and facial hair, all shape passed (built
    detail in `PRIORITIES_ARCHIVE.md`). Left, in order: garments (part list to design first),
    the creator pickers, mirror and guest variant, the lines package (ruling 13), creator
    follow-ups, the owner's look at the creator and the pets.
3. **Crops: built 2026-12-05d** (note 123): all 27 crops' stages, icons and seed packets in
   the new art, shape passed; the generic sets retired. Left the owner's look.
4. **UI: built 2026-12-05f** (note 124, handoff 2026-12-05f): oak, vellum and knotwork kit on
   every screen, HUD, dialogue box with initial and portrait. Owner's first comments built
   2026-12-05g (top right in Stardew's layout, contrast, can meter, tooltip, look at start,
   stump, fade). **P1b (top right shape pass, season icons) and D1 (more lines in the box,
   the dialogue key from the bindings) built 2026-12-05m.** Left: the owner's look.
5. **The village map in the new art.** Pictures in game, ground, roads as the mock, winter
   track and meandering rivers built and approved 2026-12-07 (notes 127, 128; handoff
   2026-12-07). **RV6 bank wiggle, walkers' nearer Mountain exit (W1) and the hall wing fade
   (F1) built 2026-12-07b.** Next: the **farm home** (design questions first, note 126).
6. **Item icons by the new drawing rules (note 115, owner 2026-12-07).** All sheets have a first
   drawing; **every icon sheet, wear, rocks and small placed things redrawn by the rules
   2026-12-07d to 2026-12-08d** (IR1 to IR15a; detail in note 115 and the archive).
   Tall machines (16 by 32): **all 17 done 2026-12-09**, finished stills and working loops in
   the game (keg c14 key, batches 1 to 4, note 115). Not yet watched in the running game.
   Decor (25 standing, 2026-12-10): shapes approved (ID1), own sheets by size (ID2), batch 1 fire
   pieces finished with flicker loops in the game (ID3, ID4). **Batches 2 to 4 done and approved
   2026-12-10** (ID5 to ID8g): lamp posts, rod, gourd; upright chests with paint layers and a
   lid swing; gravestone, hay bale, two lanterns; candle flames in all lamps, lanterns as night
   lights. **Batch 5 done and approved 2026-12-11** (ID9, ID9b): bird house, doghouses, cat
   trees; all 25 standing decor finished. Next: plants (23), creatures (16), ponds (2); furniture
   (68) needs a design talk.
7. **Map change speed (note 128):** built 2026-12-07; open: garbage collection from the full
   map float arrays.
8. **Night lights look (found 2026-12-11, design first):** the night wash (`0x0a1030` at 0.5,
   depth 1000, `FarmScene`) draws over the sprites, so flames and lit lantern faces go dull at
   night, and the glow is four flat rings of `0xffd27a` (`paintGlow`). Wanted: flames and lit
   faces bright above the wash, a smooth falloff; check Stardew's look first. Also `onlyAtNight`
   is stored but unread (lanterns light at dusk). Seen in a throwaway night render, 2026-12-11.
Next: plants (item 6), the night lights design (item 8), or the farm home design questions. The season polish is parked in
`PRIORITIES_LATER.md`. Every generated picture still gets a shape pass (`docs/agent-workflow.md`).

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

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
   **Later (owner, 2026-12-06):** make the wood margin around the farm narrower: today it
   reads about 5 trees deep, 2 or 3 is enough (the margin and edge woods, note 125 K6).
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
5. **The village map in the new art** (second most visited place). Bridge, building looks
   (note 126) and town plan (note 127) settled; all building pictures but the farm home built
   2026-12-06b to d (detail in note 126). **2026-12-06e: town plan revision 2 approved** (note
   127: tighter town, earth track roads at most 3 rows, one stone bridge, second Mountain
   exit). **2026-12-06f: the three home burrows redrawn at 128 by 128 with standing room**
   (owner approved; shop burrows stay). **2026-12-06g: revision 2 art and the map build done**
   (Outpost, inn, bridge deck, doors, square props; lots, roads, river, exits, places).
   Next (handoff 2026-12-06g): the owner's look, then the pictures in game. **Farm home
   parked** until after them.
6. **Other item icons, most seen first.** **Tools (51), forage (39) and fish (52) built and
   shape passed 2026-12-05m** (note 115, I1 to I4b). Next: materials, artisan goods, dishes,
   minerals.
7. **Owner comments 2026-12-07 (note 128)**, through sub-agents: "Restart this day" does
   not spawn the player at the farm (start next to the bed slept in); map changes are slow
   (find the cause, discuss speed-ups with the owner before any build). Village rivers:
   meander, not straight; the right arm (to Ring 2) wider than the left (comments 4, 5).

Next: the village build (item 5: pictures in game), then the next icon sets. The season polish is parked in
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

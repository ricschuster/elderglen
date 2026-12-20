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
2b. **New game screen** (notes 121, 122): built 2026-12-04 to 05m (detail in the archive). Left:
    garments, creator pickers, mirror and guest variant, lines package, the owner's look.
3. **Crops: built 2026-12-05d** (note 123). Left the owner's look.
4. **UI: built 2026-12-05f to m** (note 124). Left the owner's look.
5. **The village map in the new art.** Pictures in game, ground, roads as the mock, winter
   track and meandering rivers built and approved 2026-12-07 (notes 127, 128; handoff
   2026-12-07). **RV6 bank wiggle, walkers' nearer Mountain exit (W1) and the hall wing fade
   (F1) built 2026-12-07b.** **Farm home settled 2026-12-12:** the cottage as Oriel's house,
   two floors on one map (note 85), inside follows the outside (note 41 rulings); its
   interior art waits for the furniture talk.
5b. **Interiors (owner, 2026-12-13c):** the farm house (notes 133 to 135) and all twelve Hearthwell
    interiors plus the hall (note 136, V0 to V6) built and approved; house windows built in and
    approved 2026-12-17c. Left the owner's looks in game (Brimmer houses, healer, library, Outpost,
    steward). Detail in `PRIORITIES_ARCHIVE.md`.
5c. **The other buildings (owner, 2026-12-17d), outsides first, interiors later.** (1) farm
    buildings (note 137, F6 built); (2) the other seven outsides (note 138, O2 to O6 approved); (3)
    interiors later, by note 133 sets (human, elf, dwarf, wizard, small sets).
6. **Item icons by the new drawing rules (note 115).** Icons, machines, decor, fruit trees,
   young stages and all five furniture sets done and approved by 2026-12-13 (detail in
   `PRIORITIES_ARCHIVE.md`). Left: the owner's look at the in-game young trees; fruit tree sway;
   the potted fern leaflets; then creatures (note 141 settled 2026-12-20f: per band look, Old Digger 16x32, walkers turn four ways, rares own recolours; C0 references done: saved Monsters page and the owner's floor 1 to 34 shots; C1 Upper Galleries next), ponds (2). **Sellers (note 132):** S1, S2 and
   S1b built (corners sell their own core set, ruling 5); the stands (S3) are drawn in item 5b.
6b. **Farm animal pass (owner, 2026-12-19; rulings in note 140, 2026-12-19f, gate replaces Let out; A2 coop art approved 2026-12-19f; A3 barn art approved 2026-12-20; A1 gate rules built 2026-12-20b; A4 hook-up built 2026-12-20c; A5 farmstead cows built and approved 2026-12-20d):** left the owner's look at the farm herd in game.
    Random walk check (case f) fixed 2026-12-20e: the 1 s push limit spans creatures; the check no longer counts solid corners or a let-through player following an animal.
7. **Map change speed (note 128):** built 2026-12-07; open: garbage collection from the full
   map float arrays.
8. **Night lights built 2026-12-12 and 12h** (notes 129 and 131). Left: the owner's look in game, indoor look with the cottage art, window and lamp night pictures, dirty-flag light map redraw, guests lighting fires, castle sub-band light.
**F6 built 2026-12-18c** (note 137); left the owner's look in game. **5c (2), other outsides (note 138):** O0 to O2 approved 2026-12-19; O3 fisher's hut approved 2026-12-19b (burrow from the hatter's mound code); farmstead approved 2026-12-19c, its yard on the map; O4 elf house and hermit's tower approved 2026-12-19d; O5 quarry tent approved 2026-12-19e (3 by 3 lot, door (11, 9)); O6 built 2026-12-19e (pictures in game, door overlays and props for the outlying four, farmstead fence, quarry camp moved), approved 2026-12-19e. **Shop doors (note 139, settled 2026-12-19):** D2 rules built (outlying four lock, open door walked through); D3 door overlays and props go with each building's art. Creatures and ponds (item 6) after 5c. Owner's looks waiting: night out and indoors, rain, mines. Season polish parked in `PRIORITIES_LATER.md`.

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

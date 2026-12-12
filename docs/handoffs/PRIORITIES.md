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
6. **Item icons by the new drawing rules (note 115).** Every icon sheet, wear, rocks, small placed
   things and all 17 tall machines done 2026-12-07 to 09; all 25 standing decor finished and
   approved 2026-12-10 to 11 (ID1 to ID9b). **Plants** (note 115, "Plants round"): all six fruit
   trees approved 2026-12-11c (peach, pomegranate and orange have `-summer` siblings); all six own
   bare winter trees approved by 2026-12-12 (FT7f to FT12; the orange bare too, owner
   2026-12-12); the tea bush's four stages approved 2026-12-12 (TB1, one look all year); **all in game 2026-12-12b** (TS1: own sheets, season
   siblings, single fruits on the crown, the wild trees' shadow). **Young stages (2026-12-12c, d):** own per species, one look all year; all six finished, shape passed and owner fixed (YT1 to YT7c), **in game** (YT8, summer palette every season). Left: the owner's look at the in-game young trees; fruit tree sway. Then creatures (16), ponds (2); **furniture (note 130):** designed 2026-12-12; system F1 to F5 built 2026-12-12f (footprints, turns, rugs, wall pieces, sitting, table slot, lamps, hearths). Left: F6 core sets and catalogues (placeholders), the night indoors build (note 131, settled 2026-12-12) with the outdoor curve retune and rain colours by night and day (note 129 rulings 4, 8 and 9, 2026-12-12), then the art, human country first.
7. **Map change speed (note 128):** built 2026-12-07; open: garbage collection from the full
   map float arrays.
8. **Night lights look: built 2026-12-12** (note 129; owner approved the look and the unlit pictures). Left:
   the mine darkness look (`MINE_DEPTH`), colour tuning in game, guests lighting fires.
Next: the night indoors build with the outdoor curve retune (notes 131, 129) and furniture F6 (note 130), creatures and ponds (item 6), or the owner's look at
the young trees in game. The season polish is parked in `PRIORITIES_LATER.md`. Every generated picture still gets a shape pass (`docs/agent-workflow.md`).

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

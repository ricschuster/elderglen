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

1. **Sheet pipeline**, note 115 order steps 1 and 2: loader with fallback, export script,
   16 by 16 families read from PNG sheets. No change on screen; makes every later step cheap.
2. **The player on the note 15 body**: 16 by 32, four facings, four frame walk. On screen all
   the time; the villagers reuse the body. First sheet drawn through the pipeline.
3. **Crops**: growth stages, seeds and harvest icons (the core loop, always in the toolbar).
4. **UI**: toolbar, inventory, dialogue box, frame. Few pieces, seen constantly.
5. **The village map in the new art** (second most visited place).
6. **Other item icons, most seen first** (tools, forage, fish); the rest trickle.

Steps 1 and 2 together open the next session. **Parked** (not worth it now): young oak and
birch winter redraw, 36 conifer snow, 37 footprints, 38 small details, bracken, flowers, leaf
tips, shadow tuning. The owner's look at the bare trees and shadows can be one quick look.
Every generated picture still gets a shape pass (`docs/agent-workflow.md`). First glimpse and
seasons history (notes 119, 120) moved to `PRIORITIES_ARCHIVE.md` 2026-12-04.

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
5. **#951: play M3b end to end** (live checklist `docs/handoffs/PLAYCHECKS.md`, run with `/playcheck <area>`; stage jumper, note 42). Done headless 2026-11-21: Marriage, Festivals, Mines and combat, Fishing, Bundles (30 of 30), Places and other systems (handoff 2026-11-21f), Heart events (150 of 150 on the real-map build, 2026-11-22, under the sweep cap; step 5 journal replay built, owner to look and close #1003; #1002 proof moves built 2026-11-23, closes with this PR). Saves and device passed on the SM-T500 and the spouse-at-night probe passed (handoff 2026-11-21i). Farm ponds by hand passed 2026-11-22 (patch keys and stages `farm-pond-product`, `farm-pond-quest`). Tablet checks are text first (`scripts/playtest/probe.mjs`).

Decided 2026-11-18: shrine score 21, Diamond sources (floor 120 drop, Crystalarium copies, ponds, no fishing chest), Feast caps 300 and 100; multiplayer rulings for shrine, gallery, orders and player marriage are in note 53; note 12 now has the two-player wedding and divorce steps (drafted 2026-11-18, owner decided: the wedding plays after night 3 with no wait for the partner, the proposer's cabin is home, the filer pays the fee, divorce at the hall ledger (30,5)). Build with M4.

M4 built headless 2026-11-18h (note 53). Two-tablet plus desktop check ran 2026-11-19f. Guest intents built: till, plant, water, bin, harvest, axe, pickaxe (2026-11-20). Marriage ran 2026-11-21: the spouse walks out, the token needs house tier 1; #991 wedding scene has no movement, #992 beds. **Built 2026-11-21k:** player rows on Social; steps 3 to 5 and #976 were already built (issues stale). **Next:** guest animals, guest shop by hand, spouse life, divorce and children by hand, villager lock (needs guest courtship), guest pile pickup and camp chest, player rows on top of Social, file saves before release. Layout page (slices 1 to 5) waits for the owner's look.

Audio built 2026-11-21 (note 107, ADR 0017; handoff 2026-11-21g): effects, ambience, 18 music slots (6 synth placeholders), Options sliders. **Left: the owner listens** (`/audio.html` or the tablet), swaps tracks, tunes sounds.

Built 2026-11-23 (handoff 2026-11-23, one PR): energy rules (note 07), level 10 professions for foraging, mining and combat, the Hearthsilver grade (crops, forage, fish, animal goods, casks), per-person beds with Maren's room and Marl's tent (#992), #1002 proof moves, the slayer wall list and reward shop at Maren's, rare gilded creatures and dangerous mode. All left for the owner's play; the lever timing was ruled 2026-11-24 (next day, note 109).

Built 2026-11-21 (handoff 2026-11-21j): #991 wedding movement (player wedding only), #992 bed marks (nothing draws them yet), #977 injectable RNG in core. Left for the owner's look and play.

Alongside: the wiki (#910, note 100; built for every category, every item has a picture; text cleared for crops, fish, forage, items, places and rooms; draft text left for bundles, recipes, people and five gem names; left: owner reads the draft text and clears flags, gift lists (`giftsDraft`), people prose with the voice sheets, hosting after M3d), Stardew checks rows (open: SC-188 only; the rest answered or closed as ours, on purpose, 2026-11-17). M4 hosting spike filed as #948.

M4 built headless 2026-11-24 and 2026-11-25 (#1014 to #1018, detail in `PRIORITIES_ARCHIVE.md`); left the owner's two-player play and note 113 (#1024). Sim (#181) rerun 2026-11-29: Trap Catch works, the hall never finishes (note 16).

2026-11-29 (handoff 2026-11-29): #876 festival rulings built and all six in-place festivals passed by hand. **Parked build list** (not started): guest `worldfx` drift (quests, achievements, guide, wallet); guest letters beyond the Feast letter; a guest's villager spouse in the cabin (spouse room, children, divorce chest, other players at the wedding); M4 leftovers (guest animals, guest pile pickup, camp chest, villager lock); small fixes (pier gate tile, chest colour repaint, the pearl with one free slot). The spouse and M4 items stop on design gaps.

## Milestone order (ADR 0012)

M3 (close out: the owner's play), M3b ring 1 systems, M4 multiplayer, M3c story and
ending, M3d polish, then M5 and M6. Map areas (notes 71 to 78) are M3b.

## After M3b

Other open items, the layout and tiles track (note 81) and leftovers are in
`PRIORITIES_LATER.md` (not read at start).

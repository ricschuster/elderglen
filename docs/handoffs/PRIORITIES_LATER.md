# Priorities: later items

Not read at session start. Items for after M3b (other open items, the layout and tiles
track, leftovers). Moved out of `PRIORITIES.md` on 2026-11-21 to keep that file short.
The owner can ask for any of it; show it when the NOW list is done.

## Other open items (after M3b)

1. **Completion tracker (#196).** Built (PR #573), its summit lines written 2026-12-22 (note 143). Left:
   the owner's look at the summit scene and the tracker layout.
2. **Rings 2 and 3 (note 149).** Settled in outline 2026-12-26 and 27: Evenglade, the five lands, the three
   peoples, centre 2 (the crossroads) and centre 3 (the lamps, #5). Left: note 149's open list, starting with the
   stories of the road's houses, and its "Changes to pass on" to notes 00, 01, 03, 09, 113 and 114.
2b. **Ancestors' shrine (note 83).** Built to shell level 2026-11-18 (core, scene, farm hook, tests). Owner to confirm the
   placeholders listed in note 83 "Built status" (tiles, candle minimum, point total, trigger, redo). Left: art,
   real lines, the Diamond's name, fishing-chest source, camp chest items (note 22).
3. **Map areas (notes 71 to 78).** All built to shell level (#636 to #646, #649, #661).
   Left items are in each note's "Built status". Build detail is in the archive.
4. **Art direction and audio plan.** Character art (note 15), hall rooms (#335),
   audio (note 107; #527 closed).
5. **Ring 2 shape and travel (#20, M5).** Outline in note 149; the build waits for M5.

## Layout and tiles track (note 81)

Rules: `docs/design/81_layout_shared_rules.md`. Art waits for M3d.

Done, owner checked (2026-11-11): step 1 farm (note 55, #776), step 2 festival spots
(note 82), step 3 heart events and spouses (note 84, #600), step 4 interior plans
(note 86), step 11 farmhouse and cabin drafts (note 85, build issues next).

- Step 5: Layout page design note (note 87), slices 1 to 5 built (#970, #971, #984 to #986). Next: your look at `/layout.html` (`npm run dev`).
- Step 6 (owner): Hands-on play of the built areas to check placeholder metrics (paths
  2 wide, doors 1, 60 s on foot and 30 s on the horse to cross).
- Step 7: Layout page built (see step 5); one pair gap listed in `KNOWN_PAIR_GAPS` (`secret-woods` exit `to_forest`).
- Step 8: M4 spike desktop part done 2026-11-18 (note 53): the 120 by 120 cap stays (host holds all 38 maps in about 69 MB). Tablet runs done 2026-11-19; left: the jam rule with people walking, battery drain.
- Step 9: Valley maps, area by area (note 71 order), after step 6.
- Step 10: Festival layouts, from step 2.
- Step 12: Mines (the combat leftovers, #598, are closed).
- Steps 13 to 16 (M3d): `above` layer and seasonal tilesets, reference images and
  style sheet, licence ADR for generated art, the art swap.
- The other interiors are built (note 86, #853 to #860) from the checked drafts (doors 1 tile, 2026-11-12), with the
  shared test `tests/interior-reach.test.ts` and the converter
  `scripts/interiors/tmj-to-map.mjs`. Left: the owner's call on the `AISLE_EXCEPTIONS` lists, game code that reads
  `gate` (friendship doors), spouse route code (note 84), the cabin (M4).

## Parked art polish (owner, 2026-12-04)

Parked behind the biggest payoff art list (`PRIORITIES.md`). From note 120 and handoff
2026-12-04b: young oak and birch winter redraw in the bold style plus shape pass; 36 conifer
snow; 37 footprints; 38 small details; bracken; summer and spring flowers; spring leaf tips;
shadow strength on grass (alpha 0.38) and square strip ends; hedge and chest shadows; winter
stumps and logs on the grey bark ramp; frost tips on grass; one squared drift corner; drifts
and shadows checked off the farm map. Code: `shadowShape` and `SHADOW` in `src/core/shadow.ts`
are only used by tests.

## Parked M4 and spouse build list (2026-11-29, not started)

Guest `worldfx` drift (quests, achievements, guide, wallet); guest letters beyond the Feast
letter; a guest's villager spouse in the cabin (spouse room, children, divorce chest, other
players at the wedding); M4 leftovers (guest animals, guest shop by hand, guest pile pickup,
camp chest, villager lock, which needs guest courtship); small fixes (pier gate tile, chest
colour repaint, the pearl with one free slot); file saves before release. The spouse and M4
items stop on design gaps.

## Leftovers and housekeeping

- Slice 1 leftovers: #522 closed 2026-11-12 (art item moved to #335). Bundles: #181 (note 63; #201 closed).
- #904 item 4 (note 106, decided 2026-11-24): content tables to JSON (M3d), bundle code splitting,
  linting `scripts/`, unused exports. Items 1 to 3 built 2026-11-24. Repo hygiene pass done 2026-11-13.
- Art polish pass done 2026-11-12 ahead of M3d (handoff 2026-11-12q); look with
  `node scripts/playtest/artsheet.mjs`.
- Tablet follow-ups (#523; #336 closed), notes 45 and 60 open items, barn stall wing, note 54 answer
  sheet.
- Local LLM trial (owner, 2026-11-29: parked, revisit when appropriate). The machine has an RTX 3090
  (24 GB) and 220 GB RAM; Ollama holds `qwen3.6:27b` (fits on the GPU) and `qwen2.5-coder:7b`. Not as
  sub-agents (the Agent tool takes Claude models only) but as a script for bulk text drafts the owner
  reviews anyway: villager lines, wiki draft text from the voice sheets. Not for the art passes.
- Berry bushes (owner, 2026-12-27: "great in Stardew"). Today salmonberries and bramble berries only lie on the ground
  as single wild goods. Wanted: bushes that fill with berries for a few days, spring and fall, and are shaken. Needs a
  design note first (days, yield, which maps, saved or rolled) and bush art for each season.

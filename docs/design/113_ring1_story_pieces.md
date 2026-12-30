# 113. Ring 1 story pieces: build sheet (M3c)

Settled with the owner on 2026-11-24 (#176, #177, #178). Note 09 holds the characters' design (names, homes,
looks, voices, the stew quest, the note trail and the stages). This note only adds the item picks and
placeholders needed to build the ring 1 parts. Numbers are placeholders for note 07.

## Thalwen and the Homeward pin (#176)

Built: the pin sells once at 1,000,000g since note 155, first 1,500,000g ("a little under Stardew's", note 09). Used from the toolbar it takes the player home (note 156). Nothing else in ring 1; her
unfinished business, the haven elf, token and keepsake wait for ring 2 (M5).

## Rosmarin's Remembrance stew and the beach ring (#178)

- **Stew parts (owner, 2026-11-24):** cheese and potato (the inn keeper's base), honey (the store keeper's
  sweetener), dried spice berry (the retired couple's old spice; it keeps, so any season once stocked), and a
  pressed flower on top (the hat-maker's decoration; the dig-up artifact, found in any season).
- **Stew numbers (ours, placeholders):** energy 200, sells 300g, kept as a ring 1 recipe after the quest. Sits
  just above Innkeeper's roast (180, 260g) as a reward dish.
- **What M3c builds (owner):** the quest, the recipe and Rosmarin's ring shop with the **beach ring only**.
  The mountain, island and ring 3 rings join her shop with M5. Every ring costs gold and rare goods from the
  place it leads to, with no part from her requests (owner, 2026-12-26, `149_ring2_and_3_lore.md`).
- **Beach ring price (owner, placeholder):** 300,000g (400,000g until note 155), 5 Hearthsilver bars, 10 cockleshells and 10 spiral
  shells (Stardew's Water Obelisk is 500,000g, 5 iridium bars, 10 clams and 10 coral, saved Wizard's Tower
  page). No odd-request part: ring 1 rings cost gold and items only (note 114, owner 2026-11-25).
- **The witch art tests stay (owner):** `WitchTestScene` and `WitchWalkScene` are kept for the art pass
  (M3d) size checks.

## Aldreth's note trail (#177, stages 1 to 3)

- **Drops (owner accepted the draft, placeholders):** any 1 fish in the inn kitchen, any 1 jar of jam or
  pickles in the library, 10 of one crop on the Outpost step (echoing Stardew's ten beets, saved Special
  Orders page).
- **Gifts, in order:** Innkeeper's roast, 5 ember berry seeds, 3 Hearthsilver ore.
- The first note is in the Secret Woods, written to Oriel; the fourth ends at the stage 2 mark on the Outpost
  board (note 09). Stage 3, the morning after the bridge is mended, gives the carrier's mark (a new kept
  item) and one new mend on her coat (note 09).
- Ring 2 parts (her board, tokens, shop, stage 5 errands) wait for M5.

## Build order (M3c)

1. Aldreth's note trail (four notes, three drops and gifts) and the stage 2 mark.
2. Stage 3 visit after the Last Seat, with the carrier's mark.
3. The Remembrance stew quest (four villagers each tell a part), the recipe, and Rosmarin's shop with the
   beach ring.

## Open (paused 2026-11-24)

- The odd-request system: designed in note 114 (2026-11-25), built with M5.
- Build order (owner, 2026-11-24): after the M4 groups (#1014 to #1017).

## The stew quest and the ring, as built (2026-12-22, run decision, note 143)

`src/core/stew.ts`. Talk to Rosmarin and she asks; Hattie, Odette, Hester or Walter, and Cordelia then each
give one part when next talked to. The fourth teaches the recipe (world flag `stew-recipe`). Hold the stew and
talk to her. Her counter in the tower then opens the ring shop instead of the elderfruit, until the ring is
bought; the price is as above. The ring grows at a fixed spot on the farm (69,14; on the woodland farm 8,11),
and Action on its middle goes to the delta by the beach elf's house. The way back is on foot or by the pin.

- **World flags, not per player.** Note 144 lists the quest as per player. Considered: per player (one quest
  each, but one ring stands on one shared farm, and guests are M4).
- **No hearts needed to start.** Note 09 says the quest can start at any time. Considered: 2 hearts.
- **No reminder line or journal entry.** Each part is said once. Considered: a journal page (the quest screen
  holds requests only; open).
- **A fixed spot, no placing.** Considered: placing the ring like a building (more to build for one ring).
- **Destination: the delta by Thalwen's house.** Considered: the cove (reached by ferry, so the ring would skip
  its gate).
- **The counter opens the ring shop.** Considered: a new table in the tower (map and art work).
- **The ring's tile stays bare.** Once sown, nothing is tilled, planted, stood or built on its middle
  (`core/ringspot.ts`), and it takes Action only when nothing is there. The ring is not sold while something stands
  in the spot; she says what. Considered: selling it and letting the thing on top keep its Action.
- **Stand-ins:** the ring is drawn in code, the stew has no icon of its own.

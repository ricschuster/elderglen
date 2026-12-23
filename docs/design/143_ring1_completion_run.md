# 143 Ring 1 completion run

Status: running from 2026-12-22. This note carries the state of the run, so a fresh session or a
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
  - [x] D9 names and descriptions for the 60 heart gifts. Their pictures are an art job (list below).
- [ ] **E, systems left in M3b:** #951, open bugs #1142 and #1124. Last Seat numbers (#181) are settled in note
      16; the festivals (#876) are all built and only need their playtests in block F.
  - [x] E1 the double bed at the first upgrade, #1142 and the broken playtest scripts. Played by `bed.mjs`,
        `restart-day.mjs` and `touch.mjs`; #1142 was already fixed (#1153). The tablet script
        `wedding-morning.mjs` was not run.
- [ ] **A1, story art:** the bridge and its props, ten carvings, hall scene props, stew icon and fairy ring, heart event
      props. An independent reviewer passes each set.
- [ ] **F, proof:** every playtest script, the bundle and event sweeps, the long expert run, and a run
      from day 1 to the ending.
  - [ ] F1 the simulation finishes the Last Seat and reaches the ending from day 1.
  - [x] F2 `sweep.mjs`: all nine festivals with both variants, 11 of 11, and the 150 heart events (2026-12-23).
  - [ ] F3 `all.mjs`, every pass or fail playtest, on the final code.

## Where the run went on after the pause (2026-12-22)

All of this is committed on the local branch `art/other-interiors-2`, not pushed.

1. **Item table:** done, and `main` is merged in.
2. **C3 (`wip` commit):** bridge scene, Aldreth's visit and trail are built and unit tested, never played. Run
   `node scripts/playtest/ending.mjs`, look at every `ending-*.png`, fix the staging, check frame time. Then
   `hall-scenes`, `lore` and `heart-extras`.
3. **E1:** the double bed is built with old saves handled, not seen in a browser (upgrade, old save, wedding scripts,
   bedroom by day and night). Not started: lying in bed and the wake fade, #1142 (the expert run's path to 4,2),
   `restart-day.mjs`, `touch.mjs`.
4. **D1:** play the 30 scenes (`KIND=event BRANCHES=1 WORKERS=1 ONLY=<person>` with `sweep.mjs`), look at Marl 4 and 10,
   Korvi 6 and 10, Maren 2 and Dilly 6 first, and give Dilly, Korvi, Marl and Maren the last "cut a tenth" read. In heart
   events the name shows as "Rundahl", not "Old Greencoat"; emotes show as words; people flip and do not turn.
5. Scene generator for D2 on: `art-source/build/heart-events-tools/` (not in git, this machine only).
6. Then C4, C5, D2 to D6, the rest of E, and F.

## Decisions made in the run

- **First house upgrade (#1124):** it places a real double bed piece that can be slept in; the drawn
  double bed of the map goes. Considered: only a sleep mark on the drawn bed.
- **Barn and coop at night:** one hanging lantern in each. Considered: no light (Stardew, from memory,
  not checked).

- **The Last Seat scene is always the last of the six.** It waits for any other room scene, and the
  bridge's sunny day counts from it. Considered: playing it at once at the last hand-in (the doorstop
  would be gone from scenes that use it).
- **Rushie is she** (note 80). "His" in note 142 is a slip.

## Art still wanted by the story build

- Carvings drawn with a rock as a stand-in: lintel, plaque, nail, mine, deep, oak, milestone (with the chalk
  candle), stack, footbridge, delta. The doorstop and the scene props are
  rectangles in `src/scenes/story-props.ts` (list in note 144, C2).
- The 60 heart gifts (D9) still show as colour swatches. How each should look:
  - Keepsakes at 8 hearts (furniture, `<person>-token`): Half a Tally Stick: split stick, one notch; The Third Cup:
    chipped tin cup; Thursday's Quiet Bell: small dented lamb bell; Korvi's First Nail: hooked iron nail; Very Small
    Crown Stone: tiny wedge of cut stone; A Peg with a Turnip: wooden peg, turnip on top; An Inch of Pencil: chewed
    pencil stub; The Night Lamp: small brass lamp, low flame; Thing from a Pocket: odd fluffy pocket thing; The Plum
    Pot: empty clay pot; Best Hinge This Month: shining iron gate hinge; The OPEN Card: window card reading OPEN; The
    Apron Spoon: long worn wooden spoon; One End of a Rope: rope end, tight knot; The Right Bottle: full bottle, old
    label; Board from the Gap: thin board, shelf label; Plan of an Unbuilt Room: plan, round window, water stain; The
    First Chair Leg: crooked chair leg, singed; Nest from the Bucket: small round wren's nest; The Nineteenth Key: old
    key, blank tag; Cordelia's Hat Block: bare wooden head; Hat with Nobody in It: sketch of empty hat; Map as Far as
    the Gate: map, one half blank; Thistle's Blotter: blotter, backward ink; A Mitten, Too Small: tiny blue mitten;
    One Coat Button: big horn coat button; Stamp with a Boat: small blue boat stamp; Gran's Fishing Float: red float,
    painted face; The Trunk Key: shell-headed brass key; The Old Bag Strap: worn leather strap, buckle.
  - Ribbons at 10 hearts (worn on the hat, `<person>-ribbon`): Rosmarin's Hat Ribbon: old gold hat ribbon; Greencoat
    Lining: strip of green lining; Second Prize Ribbon: faded red show ribbon; The Hammer Cord: dark leather hammer
    cord; First Yard of Line: knotted measuring cord; Maren's Hand Wrap: washed linen hand wrap; Ribbon, Forty Gold:
    fine red shop ribbon; First Apron String: floury white string; Parcel Ribbon: blue parcel ribbon, creased; Young
    Tree Tie: soft loop of green twine; Old Apron Lace: worn brown leather lace; Hattie's Apron String: white apron
    string, bow; Roasting String: clean kitchen string; River Root Ribbon: muddy orange ribbon; Bandage Tie: white
    linen bandage tie; Page 211 Marker: grey silk book marker; Plumb Line Cord: chalky blue cord; First Knife Cord:
    rough cord, wood shavings; Branch Marker: bright knotted cloth strip; The 'Urgent' Ribbon: red tape, wax crumbs;
    Matching Hat Strip: plain grey felt strip; Barnaby's Hatband: hatband with pencil loop; Linnet's Hair Ribbon:
    green hair ribbon; Thistle's Page Marker: plum ribbon, frayed end; Edging with a Loose End: wool edging, loose
    thread; Lamp Holder's String: short knife-cut string; Bit of Barge Rope: frayed tarry rope; Line from the Tangle:
    kinked pale fishing line; Wrapping off a Cup: sea blue silk strip; Post Bundle Tie: brown post twine.

## Pictures for the owner (drawn, not approved by the owner)

In `art-source/build/review/`: `n1e-fisher-ingame.png`, `n2f-farm-ingame.png`, `n2g-incubator.png`,
`n1-farmstead-ingame.png`, `n3-forge-ingame.png`, `n3f-ingame.png` (mine hall, forge at night),
`n4c-tower-ingame.png`, `n8-ingame.png` (Maren's room, the tent, the elf house),
`n7b-ingame.png` (greenhouse, farm cave, barn and coop at night).

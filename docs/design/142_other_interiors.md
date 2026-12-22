# 142 The other interiors: outside the village, and the farm buildings

Status: settled 2026-12-21e (owner rulings below); the forge plan with the nook approved the same
day, and the plans of the tower, Maren's room and the tent on 2026-12-22. PRIORITIES item 5c step 3. Follows note 133 (interior art), note
136 (village interiors) and notes 137 and 138 (the approved outsides). Per ADR 0002 it follows the
idea of Stardew's interiors, not their art.

## Scope

| Building | Maps | Who | Set |
| --- | --- | --- | --- |
| Fisher's hut | `fisher-hut`, `fisher-loft` | Rushie | Brimmer (built) |
| Forest farmstead | `forest-farmstead` | Dilly | Brimmer (built), oak byre for the pen |
| Barn, coop | `barn`, `coop` (three tiers each) | The farm animals | New small set: cob and oak |
| Forge hut | `forge` | Korvi | Dwarf (built), rough stone added |
| Mine | `mine` (entrance hall), `mine-room` | Maren | Dwarf, worn, with timber props |
| Hermit's tower | `hermit-tower` | Rosmarin | New wizard set: mossy tower stone |
| Beach elf house | `beach-elf-house` | The odd elf | Elf (built) in shore materials |
| Quarry tent | `quarry-tent` | Marl | New small set: oiled canvas on dry stone |
| Greenhouse, farm cave | `greenhouse`, `farm-cave` | Nobody | New small sets, last |

This replaces note 133's set table for the fisher's hut, the farmstead (both were human cottage)
and the forge. Not here: the mine floors, and the guest cabin (note 110).

## What Stardew shows (the owner's saved images, checked 2026-12-21)

- **Fish Shop:** one plank room, a ladder on the back wall at the left, angled corners.
- **Marnie's Ranch:** shop, kitchen and animal corner share a panelled shell; the animal corner is
  told apart by straw and barrels; the three bedrooms have their own colours.
- **Blacksmith:** plank floor with a stone floor round the furnace; a bedroom behind the shop.
- **Wizard's Tower:** dark stone rim, straight walls with angled corners, stepped outline.
- **Linus's tent:** a small canvas room with a peaked back wall and a short entry.
- **Elliott's Cabin:** one plain plank rectangle.
- **Deluxe barn:** plank walls, a feed trough along the back wall, loose straw on the floor.

## Owner rulings (2026-12-21)

1. **The tower's rooms are round.** The three stacked rooms become round and slightly offset, so the
   tower feels crooked. The plant room moves down beside the entrance hall, where the lean-to stands
   outside. Considered: the checked plan with angled corners (Stardew, checked).
2. **The farmstead's shop is a burrow room.** The door is the red round door in the earth bank, so
   the shop has the rounded limewashed plaster of the home rooms; only the animal pen is oak byre.
   An exception to note 136 ruling 1. Considered: a timber shop (the village rule); one shell for
   the whole building (Stardew, checked).
3. **Maren's room and Marl's tent get a plan each.** The tent is a small room with a peaked back
   (Stardew, checked), with a dwarf's stone and tools. Maren's is a trainer's room cut into the
   rock. Both plans approved 2026-12-22. Considered: the tent only; keeping both boxes.
4. **Order:** fisher and farmstead, barn and coop, forge and mine, tower, elf house, tent,
   greenhouse and cave. Considered: barn and coop first; forge and mine first.

## Proposed (Claude)

1. **Settled rules carry over:** 3 row top walls (note 133), rounded burrow rooms and a covering per
   resident in private rooms (note 136), windows by kind and not by spot, none in rooms where the
   outside shows none (note 136 W), built-in lamps light the room.
2. **Fisher's hut:** the shop is timber with `timber-window`; the ladder leads to a rounded burrow
   bedroom with one `round-window`, as the outside shows. Layouts stay as checked.
3. **Farmstead:** the checked layout fits the outside (door left, byre right) and stays. Living
   animals are sprites, never painted into the room (note 138).
4. **Forge (plan approved 2026-12-21):** note 86 says the forge is no home, but Korvi lives and sleeps
   there (note 80 route, `bed-forge` on bare floor). A sleeping nook, 8 by 4, is cut into the slope behind the
   shop, its 2 heart door (`korvi`) in the back wall between tools and ore bins; the rest of the layout
   stays (`docs/design/drafts/interiors-draft/forge.txt`, 20 by 21, 3 row walls).
   Dressed stone at the front, bare rock at the back, the furnace glow as the main light.
5. **Mine hall:** the portal's masonry, timber props, the rails running in; the layout stays.
6. **Elf house:** the healer's grown shell in pale driftwood, reed screens, shells and one hanging
   glass float. The rounded room stays as checked.
7. **Barn and coop:** limewashed cob and oak posts as outside, a cobbled floor with straw; every
   tier is drawn, and the benches and doors keep their places.

## What the new plans must keep

- **Tower:** the counter with its serve and stock spots, `furn-stand` (the wizard furniture corner,
  note 132), the gated bedroom (`hermit`, 2 hearts), `bed-hermit`, the study and conservatory spots,
  and the `stage` layer for Rosmarin's heart events. The furniture corner's place must stay open to
  the player when the plant room moves.
- **Maren and Marl:** `spot-home-sit`, `spot-home-cook`, the bed marks and the door ends of the
  `mine` and `quarry` maps.
- **Forge:** both counter spots, `spot-forge`, `bed-forge` and the `stage` layer.
- All: `tests/interior-reach.test.ts` and `tests/villager-tiles.test.ts` pass.

## Packages

Each art package runs seed, shape pass, independent review and hand draw round, then the owner's
look in game, with a human and a Brimmer in the picture and an approved room beside it.

- **N0 maps:** 3 row top walls for the maps whose plan stays.
- **N1:** the fisher's hut and loft, then the farmstead.
- **N2:** barn and coop. The key frame is the tier 1 barn with the approved animals in it.
- **N3:** forge (map from the approved plan, a `gates.json` entry), mine hall, Maren's room (plan first).
- **N4:** the tower: round room mock-up and plan, the owner's look, then the wizard set.
- **N5:** the beach elf house. **N6:** the tent (plan first). **N7:** greenhouse and farm cave.

## Open

- Nothing on the plans: the tower, Maren's room and the tent were approved 2026-12-22
  (`docs/design/drafts/interiors-draft/`).

## Built

- **N0, the maps (2026-12-21):** every top wall in `fisher-hut`, `fisher-loft`,
  `forest-farmstead`, `beach-elf-house` and `mine` is 3 rows
  (`tests/village-top-walls.test.ts`). One empty row at the top of each (two in `mine`), then
  `grow-top-walls.mjs`. The farmstead also got one row at old row 9, between its two bands of
  rooms: the passage between the bands is one row longer, and no room or fixture was stretched.
- New sizes (width by height): fisher's hut 12 by 14, loft 11 by 12, farmstead 32 by 24, elf
  house 14 by 16, mine hall 12 by 9.
- References moved: the fisher hut's order place (`orders.json`), six walk targets in the
  `beach-elf`, `farmstead` and `delta` playtests, the farmstead's size in `interior-batch2`, and
  the aisle exceptions (by `V0_INSERTS`). The rest uses marker names and moved with the maps.
- Saves: no conversion. Nothing can be placed in these maps, and a resume position falls back to
  the door if its tile is now blocked (`resumeAt`).
- **N2a, the farm building set (2026-12-21), structure pass:** `art-source/interiors/farm/seed.py`
  writes 37 PNGs and `set-sheet.png`; `art-source/interiors/keyframe_farm.py` writes
  `art-source/build/review/n2a-keyframe-barn.png` (the tier 1 barn and the tier 0 coop from the map
  JSON, beside the approved farm house and outsides). Art source only, nothing in game.
  - **What the map means:** the `bench-*` markers are the feeding bench (6 places in the barn, 4 in
    the coop) on the back wall's bottom row. The short inner wall in the barn (row 9, columns 1 to
    4, and the single cell at 4, 11) is the stall wing, cosmetic only (note 68, SC-69).
  - **Tiles:** `face-plain-0`, `-plain-1`, `-post`, `-brace-left`, `-brace-right`, `-window`,
    `-patch` (16 by 48: limewashed cob, a fieldstone footing, a heavy tie beam); `cobble-a` to
    `cobble-e` (48 by 48); `straw-0` to `straw-2`, `straw-few`, `straw-bed` (overlays); `doorway`;
    `trough-left`, `-mid`, `-right` and the lower `trough-low-*` for the coop, each empty and
    `-hay`; `hopper` (16 by 48), `hay-store` (32 by 48); `partition-mid`, `-end`, `-post`;
    `nest-boxes` and `perch` (32 by 32, coop only). Wall tops, the rim rule and `void` are the
    human set's.
  - **Join rule:** all cobble blocks share the same plain stones round their edge and wrap, so any
    block joins any other; the seed stops if the outer 4 px of two blocks differ. The key frame
    picks blocks so that no two neighbours are the same.
  - **Judgement calls:** the stall walls are oak boarding standing on the floor, not cob, so the
    picker must treat those five cells as floor with a partition on top. The game keeps no hay
    per bench (only `fed` per animal), so the number of filled places must come from the animals
    fed that day. The hopper belongs there only once a silo stands (note 23). Every fixture stands
    on the wall's bottom row, so no walkable tile changes. A post keeps both its braces inside
    one tier's columns, so no tier cuts a brace. The heater and the incubator have no picture yet.
  - **For the shape pass:** the footing is two even courses of blocks (make it fieldstone, as
    outside); the cobbles are even in size and a little cool beside the farm house flags; the tan
    stones cluster mid block; packed hay in the trough and crib is noise (give it locks and a lit
    top); `straw-few` reads as a twig and its repeats show; the hopper's chute is blue green;
    beam, posts and braces are straight bars (adze marks, joints); the boards of the partition
    are darker than the other oak; the barn's right side is bare at tier 2.
- **N1a, the fisher's hut and loft (2026-12-21):** both maps draw with the Brimmer set
  (`interior-rooms.json`); layouts unchanged. Seven seeded pieces
  (`art-source/interiors/brimmer/seed_fisher.py`, packed by `export.py` `FISHER`, appended, no
  existing cell changed); the shape pass follows.
  - Pieces: `fish-counter` 64x32 (the approved counter front, a slab of fish, the scales),
    `rod-rack` 32x32, `fish-tank` 32x32, `loft-ladder` 32x48 (up the top wall to a hatch),
    `net-post` 16x32 (net and floats), `creel-stack` 16x32, `sea-chest` 32x32.
  - Hut: the ladder over the gate, rod rack, tank, a range and counter run, the fish counter, the
    net post and creels at the side walls, rag runner, the timber round table with a table lamp,
    two timber windows. Rushie's loft: bed, favour shelf, one round window, the round burrow table
    with a table lamp, rug and sea chest; `wallpaper-moss` with `floor-rush`.
  - Judgement calls: the stove is the approved kitchen range with a counter, not another house's
    hearth (it keeps the small glow it has in the other kitchens); the net stands on a post (the
    top wall has no room for a hung one). A room plan may list
    `floorExits`: exit cells drawn as floor, so the ladder foot has no doorway mat under it.
    `check_hung.py` covers both maps and counts the ladder as standing.
  - Review image: `art-source/build/review/n1a-fisher.png` (`review_n1a.py`).
- **N2b, the farm set's shape pass (2026-12-21):** `art-source/interiors/farm/hand_farm.py` redraws
  29 of the 37 PNGs from hand coordinates (no scatter, no random numbers), judged at 8x and on the
  key frame, two fix rounds. Sizes, names and maps unchanged; `SHAPED` in `seed.py` holds them, even
  with `--force`. Art source only.
  - Footing: rough fieldstone with broken joints, the edge stones shared by both variants. Cobbles:
    hand placed stones of different sizes in the warm flag colour, a few tan and grey ones spread
    out; the join check passes. Beam, posts and braces: hewn edges, adze marks, pegs. Straw: low,
    nearly level stalks. Hay: clumps with a lit top and a shaded foot. Hopper: a boarded chute
    that drops hay into an open box. Partition: the lighter oak of the other pieces.
  - Key frame: no window in a tier's right corner; the tier 2 bay has a third post and braces (the
    coop's corner window at column 13 moved to 15). The strip per column is set only in
    `keyframe_farm.py` until the barn draws in game.
  - Review images: `art-source/build/review/n2b-keyframe-barn.png` (barn tiers 0 to 2, coop tiers 0
    and 2) and `n2b-before-after.png`.
- **N1b, the fisher shape pass (2026-12-21):** the seven N1a pieces redrawn from hand coordinates by
  `art-source/interiors/brimmer/hand_fisher.py`. Sizes, names and room plans are unchanged; the PNGs are
  the source (`SHAPED` in `seed_fisher.py`). Only those 7 sheet cells changed. Review:
  `art-source/build/review/n1b-fisher.png` (`review_n1b.py`).
  - **creel-stack:** two bellied creels in an over-under weave, bound lids, straps, one fish tail.
  - **rod-rack:** three slanted tapering rods with reels, lines, floats and a hook in an oak rack.
  - **net-post:** a diamond mesh lashed over a peg rail, gathered into a hanging fold between two posts,
    with cork floats.
  - **loft-ladder:** the rails lean into a dark opening that sits inside the wall face, below the rim.
  - **fish-tank:** a clear waterline, glass glints and two plain silver fish.
  - **fish-counter, sea-chest:** three caught fish on ice; boards, grain, riveted straps and wear.
- **Review: N2c, the barn and coop set (2026-12-21):** read at 1x, 3x and 8x, the floor tiled 26 by
  15. Review only, nothing drawn. **Verdict: one more hand round, then the owner's look.** Ramp
  steps are `px` names; F is a `face-*` strip.
  - **Must 1, floor:** the shared edge stones carry dirt gaps (`bark` 4), so the same brown star
    shows at every block corner, every 3 tiles. In all five `cobble-*`, turn the shared gaps at
    x 42 to 47 and x 0 to 5, rows 20 to 22, 35 to 36 and 43 to 47, into joint (`wool` 3), 1 px
    wide, spare pixels to stone (`bark` 5). Gaps stay only in the inner stones.
  - **Must 2, `nest-boxes`:** reads as a bookcase with loaves. Round the top corners of each
    opening (3, 2, 1 px of `siding` 4), a 3 px front lip, hay as a hollow (high at both sides, low
    and dark in the middle), two or three stalks over each lip.
  - **Must 3, braces (F `brace-left`, `-right`):** the upper ends stop short of the beam, cut
    square in mid plaster, and the edge jogs at mid length like a broken stick. Run the end up to
    row 14 under the beam; one even edge; take out the inner dark pixels.
  - **Must 4, largest tiers bare (key frame):** the barn's east side and the coop's right half
    have only posts. Barn: a second `hay-store` at columns 21 and 22 in place of the third post
    and braces. Coop: a second `nest-boxes` at 13 and 14, a second `perch` at 19 and 20, straw below.
  - **Must 5, coop windows (key frame):** the tier 0 outside has no window (note 136 W). None at
    tier 0, column 5 from tier 1, column 15 at tier 2, column 19 out.
  - **Should:** (6) `partition-post` stands 4 px left of the post of `partition-end`; (7) hay in the
    trough is one stamp with a comb of dark notches along the top, wants a second middle and an
    uneven crest; (8) `perch` reads as a fence, wants stepped poles; (9) the footing is small,
    dark and busy beside the outside's long blocks; (10) the hopper's bands are navy, wants
    `stone`; (11) the barn window's sill sinks into the hay, move it up 2 px; (12) the coop's
    `patch` at column 2 shows behind the perch, take it out.
  - **Nice:** (13) the bump under the beam on every second strip; (14) the crib's hay is even
    noise; (15) stubby dark ends on `straw-2` and `straw-few`; (16) one shadow under the whole
    trough, not one per tile.
  - **Holds, do not touch:** plaster, beam and post, window drawing, stone sizes and floor colour,
    empty troughs, partition boards, crib frame, `straw-bed`, doorway, scale and light. Animals
    and people stand out. Inside and outside are one building. Nothing sits too close to
    Stardew's barn or coop (from general knowledge, not checked).
- **Review: N1c, the fisher's hut and loft (2026-12-21):** read at 1x, 3x and 8x beside the
  approved counter, tool rack, display, dresser, toy crate and bins. Review only, nothing edited.
  **Verdict: one more hand round first, then the owner's look.** The hut reads as a fisher's shop at a
  glance (fish on ice, tank, rods); the way up does not, and the net cannot be read.
  - **Must:** (1) `loft-ladder` reads as a high stool under a box lid: the frame's lower lip (rows 23
    to 25) cuts it in two, the rails step outward at rows 29 and 38, the rungs are few and uneven.
    Straight rails from row 16 to 47 passing over the lip, six even rungs, lamp glow in the
    hole. (2) `net-post` reads as a torn scroll: the mesh is one or two pixels in the
    floor's own tones. A fishing net draped over the rail in open diamonds, with bigger floats
    along its lower edge.
  - **Should:** (3) `fish-counter`: the framed tray hangs over the counter's front edge and looks like
    a picture, close to the tank; sink it into the top, and make the third fish differ. (4)
    `creel-stack`: the blue tail reads as a sprout; a silver fish across the lid. (5) `fish-tank`:
    the small fish's nose touches the big one's tail; part them. (6) The loft is any Brimmer's
    bedroom; lay a rope coil and a float on the `sea-chest` lid (rows 0 to 9 are free).
  - **Nice:** (7) `rod-rack`: the middle line runs into the third rod; three equal slants. (8) The
    dark nicks on the counter doors read as stray pixels.
  - **Holds, do not touch:** both room plans, tank frame and water, reels and cork grips, creel weave,
    chest body, straps and lock, counter front and scales; scale, light, outline and palette. No piece
    sits too close to Stardew's (from general knowledge, not checked); only the settled ladder place,
    back wall left, is shared with its Fish Shop.
- **N2d, the farm set's hand round after the N2c review (2026-12-21):** drawn by
  `art-source/interiors/farm/hand_farm.py`, placements in `keyframe_farm.py`. Art source only; sizes,
  old names and maps unchanged. New pieces: `trough-mid-hay-b` and `trough-low-mid-hay-b`. Review
  images: `art-source/build/review/n2d-keyframe-barn.png` and `n2d-before-after.png`.
  1. **Done:** no dirt gap on the shared ring of the cobbles, joints 1 px; the join check passes.
  2. **Done, still weak:** `nest-boxes` has round top corners, a lip and hay hollows; at 1x the dark
     openings still read more as holes than as nests.
  3. **Changed:** the whole brace runs 6 px higher, so its end leaves the beam in one stepped line.
     Capping it where it was left a knee or a square block.
  4. **Done:** a second hay store (barn, columns 21 and 22), second nest boxes and perch with straw
     (coop). Nothing collided, so no column moved.
  5. **Done:** coop windows at column 5 from tier 1 and column 15 at tier 2.
  6. **Done:** `partition-post` in line with `partition-end`.
  7. **Done:** two middles used in turn, an uneven crest over the back edge, no notches.
  8. **Done:** three poles stepped on slanted rails.
  9. **Done:** two calm courses of long stones, no black.
  10. **Done:** stone hopper bands.
  11. **Changed:** sill and window up 2 px, the top frame one row thinner so it clears the beam.
  12. **Done:** the coop's patch is gone.
  13. **Done:** the bump is on `plain-0` only.
  14. **Done:** the hay store holds a few large clumps lit from the upper left.
  15. **Done:** longer stalks on `straw-2` and `straw-few` (`straw-bed` is unchanged).
  16. **Done in the key frame:** one shadow under the whole trough run. The later game package needs
      the same, and must alternate the two hay middles.
- **N2e, the last hand round on three farm pieces (2026-12-21):** `nest-boxes`, `perch` and the
  footing of all seven `face-*` strips, new designs in `hand_farm.py`. Sizes, names, placements and
  maps are unchanged. Review: `art-source/build/review/n2e-keyframe-barn.png` and
  `n2e-before-after.png`.
  1. **`nest-boxes`:** two wide boxes on legs under a sloping lid, a round straw nest in each behind
     a dark front board, stalks hanging over. The hollow is mid straw: a dark one read as an eye.
     Dropped: an open box without a lid, baskets on a bench, three narrow boxes.
  2. **`perch`:** two rails leaning on the wall, three round poles of one length with sawn ends, straw
     below. Dropped: upright rails, two poles on forked posts, bent branches.
  3. **Footing:** uneven fieldstone in four variants, some stones two courses tall. Columns 0 and 15
     are the same in all, and `hand_farm.py` checks every pair of strips.
- **N1d, the fisher hand draw round (2026-12-21):** the N1c findings, drawn in `hand_fisher.py`.
  Sizes, names and room plans are unchanged; only the 7 fisher sheet cells changed. Review:
  `art-source/build/review/n1d-fisher.png` (`review_n1d.py`).
  1. **Done:** two straight rails over the hatch lip, six even rungs, lamp glow in the hole.
  2. **Changed:** one net over the rail in open diamonds with three floats on a scalloped rope. It
     also has a sagging second rope and is drawn in at the waist, because with straight sides it read
     as a trellis.
  3. **Done:** the tray ends above the counter's lit edge; the third fish is a longer silver one.
  4. **Done:** a silver fish lies across the upper lid.
  5. **Changed:** the big fish moved 1 px left (to x4, the range the review gave) and the small one is
     8 wide from x18.
  6. **Done:** a rope coil and a red and cream float on the chest lid.
  7. **Changed:** the middle line ends at y9 with its hook curled to the left, clear of the third rod.
  8. **Done:** the nicks on the doors are gone.
- **N2f, the barn and coop draw in game (2026-12-21):** maps `barn` and `coop` draw the farm set
  at every tier, as the N2e key frame composes it. Drawing only: maps, collision, feeding and the
  animals are unchanged.
  - **Code:** sheets `interior-farm-*` (`export.py farm`); rules in `src/core/farm-interior.ts`,
    placements in `src/content/farm-interiors.json`; the wall tops, rim and void are the human
    set's. The barn's five stall cells draw as floor with the partition standing on them.
  - **Troughs:** one place shows hay for each animal of the building that is in and has eaten
    today (`Animal.fed`; the game keeps no hay per bench), so an animal that grazed and came in
    counts too.
  - **Hopper:** only once a silo stands, at every tier. The placeholder chute of the largest coop
    and barn, which did not look at the silo, is gone, as are the placeholder bench boxes.
  - **Windows:** the day patch of the other interiors and a night picture of the glass alone
    (`farm/window-night.png`).
  - **Left:** the incubator keeps its placeholder box (no picture yet), the heater has none, and
    the "Feeding Bench" name tag covers part of the troughs.
  - Review image: `art-source/build/review/n2f-farm-ingame.png`
    (`scripts/playtest/farm-interior-look.mjs`).
- **N2g, the coop's incubator (2026-12-21):** `incubator` and `incubator-egg` 16x32 (`hand_farm.py`)
  replace the placeholder box: an oak box on legs with a brass vent, a small glazed door over a straw
  bed and a covered brass oil lamp below. With an egg in, the egg shows against a gold glow and the
  lamp's slot is bright. Dropped: a straw dome with a round port, a low chest with a glazed front.
  - **Wall:** the coop's first post and braces moved one column left (9 to 11), clear of the
    incubator at 12. The left brace is mostly behind the nest boxes, at the smallest coop too.
  - **Night:** the glass has the lamps' soft halo while an egg is in. Drawing only: it lifts no
    light pool, so the box itself stays in the dark colours and the halo looks pink.
  - Review image: `art-source/build/review/n2g-incubator.png`, its game pictures from
    `farm-interior-look.mjs <out dir> incubator`.
- **N1e, the net tub and the in-game look (2026-12-21):** `net-post` is gone; `net-tub` 16x32 stands on
  the same tiles: a landing net in a stave tub, its bag over the rim, one cork float (`hand_fisher.py`).
  Only that sheet cell changed. Review: `art-source/build/review/n1e-fisher-ingame.png`, from
  `scripts/playtest/fisher-interior-look.mjs`.
  - **Holds in game:** the ladder up (Action at its foot, with the hearts) and back, the solid tiles,
    lamp and window light, no placeholder pictures.
  - **Open, every room plan:** the built-ins are painted into the ground picture, so anyone behind a
    counter or chest is drawn standing on it (Rushie at her counter, the general store too). The
    space outside the walls is near-black beside the rooms and pure black further out, with a visible edge.
  - **Open, the hut:** Rushie's bed mark is on the shop floor at 2,6, not in the loft; by night the
    ladder, rods, counter and net are nearly dark, as the only lamp stands on the right.
- **N1f, the forest farmstead (2026-12-21):** map `forest-farmstead` draws with the Brimmer set, layout
  unchanged: Dilly's bedroom (`wallpaper-daisy` with `floor-birch`), living room, kitchen, pantry and shop
  are rounded burrow rooms, the animal pen is the oak byre. Not yet seen in a browser. Review:
  `art-source/build/review/n1f-farmstead.png` (`review_n1f.py`).
  - **Pieces**, drawn once from hand coordinates (`hand_farmstead.py`, packed by `export.py` `FARMSTEAD`;
    no existing cell changed): `keepers-counter` 80x32 (a measure of feed, a scoop, a brass bell),
    `halter-rack` 48x48 (collars with bells, a rope, pails, a brush), `feed-sacks` 48x48, `hay-barrow`
    32x48, `egg-basket` 32x32, `pump-trough` 48x32, `milk-churns` 32x32, `keepers-hearth` 48x48 (unlit),
    `byre-sill` 16x32 (flat). Dropped after a try at 1x: a scoop with a hand bell, an open peg frame, feed
    bins, corded bales, a tray of eggs, an oak tub, loose pails, a square stone hearth.
  - **Byre:** a third look `y` in the Brimmer set wears the barn's strips and cobbles (`int-farm-*`); the
    floor mix `knight` lays the cobbles as `farm-interior.ts` does. Oak posts and braces in three bays, hay
    stores and one trough run. The join to the shop is an oak post over an oak sill.
  - **Judgement calls:** three round windows (bedroom, living room, shop) against two outside, as the
    shop is the room behind the red door. The pen has no window: the outside byre is an open front. The
    trough hay is painted and does not follow any feeding.
  - **Fisher's hut:** a wall lamp at column 3 for the dark left half of the shop.
  - `check_hung.py` covers the farmstead and passes.
- **N1g, the farmstead's hand draw round (2026-12-21):** the review fixes for N1f; map, collision and spots
  unchanged, not yet seen in a browser. Review: `art-source/build/review/n1g-farmstead.png` (`review_n1g.py`,
  with before and after).
  - **Side wall passages:** a passage takes an optional `blind` in `interior-rooms.json`: the wall above it is
    wall top, with no face of its own. That face showed as a sliver between two rims: the white curl at the
    living room's right end, the slats over the byre opening. Only the farmstead's four side passages use it;
    the picks of every other room plan are identical to before. Others may show the same sliver.
  - **Byre opening:** `byre-sill` is now three worn doorstep stones level with both floors, over the whole
    opening; `byre-post` 16x32 ends the wall above it.
  - **Hearth:** `hearth-bench` 32x16, a low oak bench with a red cushion, stands on the settle's two solid
    tiles, so the row before the hearth is clear floor. The kettle has a lit rim and handle.
  - **Redrawn:** `hay-barrow`, the halters, bells and rope of `halter-rack`, the feed measure of
    `keepers-counter` (scoop in the grain), `egg-basket` and `milk-churns` smaller.
  - **New:** `dairy-shelf` 32x32 (cheeses, butter, crocks) for the shop's two pantry shelves, `hay-trusses`
    32x48 for the second hay store, `straw-drift` 48x32 for one straw bed. The `int-farm-*` pieces are unchanged.
- **N3a, the forge map (2026-12-21):** `forge.json` is the approved plan
  (`scripts/interiors/tmj-to-map.mjs forge`), 20 by 21 with 3 row top walls; map and rules only,
  no drawing. The outside door is narrowed to 1 tile (the west one, as before), and the `stage`
  layer is kept.
  - The old workshop and counter layout moved 5 rows down as one block, so every counter,
    service, forge spot and stage place is at the same column, 5 rows lower. `bed-forge` moved
    from 2,8 to 3,4 in the nook.
  - New: `spot-home-cook` (6,4), `spot-home-sit` (7,5) and the 2 wide gate `door-gated-korvi`
    (5 and 6,9; `korvi` in `gates.json`, 2 hearts). Korvi's `home` stops (6:30 and 20:00) now
    resolve to the nook's sitting spot, not the stock spot.
  - Aisle exceptions: the old strips, moved, and three corners of the nook.
  - Not touched: `src/scenes/interior-plans.ts` (nothing imports it; it still holds the old
    forge rows).
- **N3b, the forge inside (2026-12-21):** map `forge` draws with the dwarf set; map, collision and spots
  unchanged, not yet seen in a browser. Review: `art-source/build/review/n3b-forge.png` (`review_n3b.py`;
  `n3b-designs.png` shows both designs of the main pieces in place).
  - **Shell** (`dwarf/seed_forge.py`): `face-rock-0` to `-5`, one wall of boulders as on the outside's slope,
    cut in six strips that go in order; `face-join-l`, dressed stone broken off against the rock;
    `rough-a` to `-d`, a worn floor of uneven slabs. Two new looks in the dwarf set: `r` (rock, no
    pilasters) for the workshop and `n` (rock, vaulted and rounded) for the nook. The shop keeps the
    library's dressed stone, pilasters and flags. The nook's own covering is `floor-rune`, used by nobody else.
  - **Pieces** (`dwarf/hand_forge.py`, packed by `export.py dwarf`, no existing cell changed): `furnace` 48x64
    and `furnace-lit` (stepped hood, the outside's diamond keystone, bellows), `anvil-block`, `smith-bench`
    and `ingot-stack` 32x32, `coal-bunker` and `nook-table` 16x40, `quench-trough` 16x32, `tool-wall` 64x40,
    `ore-bins` and `smith-counter` 64x32, `arms-display` and `bed-korvi` 32x48, and two flat mats,
    `mat-worn` 48x32 and `mat-worn-long` 64x32. The bed is the approved stone bed with a slate blue blanket.
  - **Reused:** the brass pilaster lamp (two, at the nook's opening), the dwarf wall lamp, iron shelf, stove,
    larder, kitchen counter, moss plant and `forged-rug-0`.
  - **Dropped designs:** a sheet iron hood over an open coal table (too near the village smithy's forge),
    tools on a bare rail (lost against the wall), oak ore bins, the library's counter (too fine), a mail
    shirt on a post (reads as a person), the village smithy's anvil on its log.
  - **Judgement calls:** no windows, as the outside shows none. The furnace is in the set's `lamps`, so it
    is lit as the hearths are, with the stone hearth's radius of 4. The rock join stands left of the
    furnace, where the mason's work ends. The wall over the side passage uses `blind` (N1g).
- **N3c, the forge's hand draw round (2026-12-21):** the review fixes for N3b; map, collision and spots
  unchanged, not yet seen in a browser. Review: `art-source/build/review/n3c-forge.png` (`review_n3c.py`, with
  before and after).
  - **Lamps:** the two brass lamps at the nook's opening are gone (they straddled its rim). Two dwarf wall
    lamps hang over the ore bins instead, the only shop wall with clear space; same radius of 2, so the
    counter side is dimmer after dark.
  - **Redrawn:** `quench-trough` (thick lip, water let in, tongs across, steam), `nook-table` (shallow top,
    front edge, block legs, only candle and mug), `smith-bench` (leg vice, scarred top, hammer), `bed-korvi`
    (its own picture now: a recess in the rough rock; the approved stone bed is untouched), and
    `mat-worn-long` (woven, hem, fringe, three diamonds, trodden threads).
  - **Dropped:** `mat-worn`. The workshop has plain floor there.
  - **Nook passage:** the shop's square flags run up to `nook-sill` 32x16, two flat doorstep stones, where the
    carved floor begins.
  - **Shell:** no dark slab in the edge the four `rough` blocks share (it made the 3 tile grid), and none at all
    in `b` and `d`. The boulders lean, with slanting fissures and some joints closed. `face-join-l` breaks off
    in clear steps and has lost the cut boss that read as a keyhole.
  - **Small:** lit facets on the coal, an outlined top course on the furnace, a dark ledge on `tool-wall` behind
    Korvi's head, a larger hammer on the anvil.
  - **New:** `first-hammer` 16x32 (hung), Korvi's first hammer on a red cord over her shelf. A proposal: no note
    names a personal thing of hers, only that she is generous with fire (note 90) and shows an alloy (note 62).
  - **Open:** the game draws no leaf on any gated doorway: `gateShut` only blocks the step and gives the line.
    So this opening looks the same shut and open, as the library's does.
- **F1, people among the furniture (2026-12-21):** drawing faults of every furnished interior; no map,
  collision, placement or art changed.
  - **Depth:** the standing built-ins of a room plan are images sorted by their foot row, so people
    pass behind and in front of them. `src/content/room-pieces.json` gives each built-in its class
    (`floor`, `wall`, `top`, `standing`); a name in no list is an error, so a new piece needs a line
    there. Rugs and wall pieces stay in the ground picture. Light, night glass and hung lamps that
    fall on a standing piece are drawn again on it, cut to its shape (`src/core/room-pieces.ts`,
    `src/scenes/room-pieces-draw.ts`), so an empty room looks as before.
  - **Outside the walls:** the camera's background is the warm near-black in every interior drawn in
    an art set, the farm house, cellar and hall too, and in the heart events played there.
  - **Name tags:** in a map with a room plan, the barn and the coop, the tags of drawn counters,
    troughs and inner doors hide, and the way out's "Door" shows only near the player.
  - **Rushie's bed** is `bed-fisher` in the loft (`fisher-loft/bed-fisher` in `villagers.json`). She is
    in the hut until 21:30 and then in the loft, without a walk up the ladder.
  - **Open:** the hall's six plaque marks (`drawPlaqueMarks`) are drawn on every map, not only in the
    hall; in the general store and the farmstead they show on a wall.
  - Review image: `art-source/build/review/f1-interior-depth.png`
    (`scripts/playtest/interior-depth-look.mjs`).
- **N3d, the mine's entrance hall (2026-12-21):** map `mine` draws with the dwarf set; map, collision, spots
  and `stage` layer unchanged, the mine floors and Maren's room untouched, not yet seen in a browser. Review:
  `art-source/build/review/n3d-mine-hall.png` (`review_n3d.py`, with both designs of each main piece in place).
  - **Shell:** the forge's look `r`. Dressed stone (columns 1 to 7) stops at `face-join-l`, bare rock beyond it;
    `prop-set` 48x48, a timber prop on a stone foot with a beam into the corner, stands at the join and carries
    the rock end. No windows, no pilasters.
  - **Pieces** (`dwarf/hand_mine.py`, packed by `export.py dwarf`, no existing cell changed), one for each thing
    the map already held: `mine-lift` 32x64 (an iron cage in a shaft under the portal's white teeth and
    diamond), `mine-stairs` 32x48 (the way down), `trainer-bench` 32x48 (the three starter weapons, the box of
    lost things), `ore-cart` 16x32 (the ore bin), `slayer-board` 16x32 (the wall list, over the open tile it is
    read from), `practice-dummy` 16x32. Also `pick-peg` 16x32 (hung) and the approved dwarf wall lamp, twice.
  - **Flat:** `rail-run` 32x80, from the way out to the cart; `side-sill` 16x16, the step to Maren's room;
    `floor-slab-a` and `-b` 32x16, over two crossings of joints that all four `rough` blocks share and that
    showed every 3 tiles.
  - **Dropped designs:** a timber headframe with a wheel (reads as a well), a ladder in a round shaft (the map
    says stairs), a tub of swords with a buckler (hides the three weapons), an oak ore tub (lost among the
    timber), a slate with chalk tallies, a rope wound post (does not read as a dummy).
  - **Judgement calls:** the ore bin is the cart, so what is sold leaves on the rails. The side doorway is a
    `floorExits` cell with a `blind` wall above it (N1g). The name tags of the drawn pieces hide, as F1 does.
  - **Open:** Maren's sparring stop stays where it was, some tiles from the dummy. The lamps (radius 2) leave the
    stairs and the lower floor dim after dark.
- **N3f, the mine hall's review and hand draw round (2026-12-22):** by someone who did not draw it; map,
  collision and spots unchanged. Review: `art-source/build/review/n3f-mine-hall.png` (`review_n3f.py`, before and
  after) and `n3f-ingame.png` (the hall by day and night, the forge at night).
  - **Found and redrawn:** `floor-slab-a` and `-b` had no joint on their lit sides and lay on the floor like
    paper: they now only paint over one joint each of the crossing the four blocks share, so two slabs become one
    and every edge is a joint that was there. `mine-stairs` ran out below its arch as a ladder: the arch stands on
    the floor, with a keystone and foot stones, and the flight narrows and darkens inside it. `mine-lift` flickered
    with 1 px bars: corner posts, one gate bar a side, a hand rail, lamplit boards behind, whole jambs.
    `practice-dummy` keeps to columns 2 to 15 and the stairs moved 2 px left, so the two are clear of each other.
  - **Small:** an iron strap for two stray pixels on `prop-set`, an iron coupling on `ore-cart` (the brass one
    read as a nose), a boot and a strap in the trainer's box, a narrower `pick-peg` that no longer touches the
    lift, a trodden hollow for the three lines on `side-sill`. `slayer-board` and `rail-run` passed as they were.
  - **Light:** new `beam-lantern` 16x32, hung from the beam by the stairs (radius 6), and the lamp in the lift's
    cage now throws light (radius 5). A set may give `pools` in `interior-rooms.json`: a light's radius and the
    offset of its middle. Without it a wide piece's pool sits on its left tile, which is why the forge's furnace
    missed the anvil. The furnace is now centred on its fire with radius 7 (was 4).
  - **Open:** the other wide hearths (`hearth`, `hearth-wide`, `hearth-healer`) still have the off centre pool, left
    as asked. The floor by the way out stays dim after dark. Pools pass through walls, as everywhere.
- **N3e, N4a, N6a, the maps (2026-12-22):** `mine-room`, `hermit-tower` and `quarry-tent` are made
  from the approved plans with `tmj-to-map.mjs`; layouts unchanged, placeholder tiles until the art.
  - Sizes (width by height): Maren's room 14 by 15 (was 10 by 8), the tower 23 by 36 (19 by 28),
    Marl's tent 12 by 13 (10 by 8).
  - Moved: every marker is kept. The tower's `stage` marks and paths are set again in the same
    rooms (entry hall door, study centre, left and right, counter room front and counter, bedroom
    back). The `left_to_right` path now stays inside the study. Maren's sparring stop (`dummy`) is
    at 8,4 in the mine hall, so the tile below the practice dummy stays free for the player and the
    stairs arrival stays open.
  - The converter keeps an outside door 1 tile (the second door tile of a plan is wall), takes a
    service name without a number, and matches old services by name.
  - Aisle exceptions for the three maps; one rock step in Maren's room has a single wall row above it.
  - Saves: no conversion. Nothing can be placed in these maps, and a resume position falls back to
    the door if its tile is now blocked (`resumeAt`).
- **N4b, the hermit's tower inside (2026-12-22):** map `hermit-tower` draws with a new set, `wizard`; map,
  collision, spots and `stage` layer unchanged. Seen in the browser by day and night. Not yet reviewed. Review:
  `art-source/build/review/n4b-tower.png` (`review_n4b.py`: 3x beside the forge and the outside, 1x, a stand in for
  night, every piece at 4x) and `n4b-tower-ingame.png`.
  - **Shell** (`wizard/shell.py`): one picture of the whole map, `tower-shell` 368x576, since no cell rule can follow a
    round wall. Each round room is a pair of half ellipses through the steps of its tiles. Its back wall is the inside
    of a cylinder: a curved foot, tilted courses, stones that narrow toward the sides, moss in the joints. The two
    doorways between rooms are stone steps up. A plan in `interior-rooms.json` may name such a `shell`; `paintRooms`
    then composes no cells.
  - **Floors:** the hall's flags lie in rings, the study has weathered boards cut round in a ring of stone, the plant
    room sunk flags on earth. The bedroom's own covering is a round braided rug, wall to wall, with a small moon and stars.
  - **Pieces** (`wizard/hand_tower.py`, packed by `export.py wizard`, no other set touched): hall `jar-shelf` 48x48,
    `tall-shelf` 16x48, `hermit-counter` 64x32, `bird-perch` 32x56, `toadstool-log` 16x24, `rug-braided` 64x32; plant room
    `planter-long` 96x40, `stone-basin`, `potting-corner` 32x32, `stand-wizard` 16x32, `rug-roll` 16x16; study
    `book-shelf-low` 48x32, `scroll-shelf` 16x48, `book-table`, `cauldron`, `hermit-stove` 32x48, `loose-pages` 16x16;
    bedroom `bed-hermit` 32x56, `keepsake-shelf` 48x40 (her hat on top), `night-table` 32x32, `book-pile` 16x24. Hung:
    `window` 24x24 with its night picture, `herb-string` 48x20 and `herb-string-b` 32x20.
  - **Reused:** the core set's wall lamp (four), glass orb lamp and starry chair; the last two stand in the furniture corner.
  - **Light:** the lamps, the cauldron, the stove and every painted candle, by `pools`.
  - **Judgement calls:** round windows only in the study and the bedroom, as the outside shows none on the ground floor.
    The perch holds a nest and a seed cup but no bird (living animals are sprites). The covering takes the place of the
    plan's bedroom rug. The name tags of the counter and the stand hide, as F1 does.
  - **Open:** the gate to the bedroom shows no leaf, as in the forge. Where the curve cuts a tile, feet can stand up to
    5 px over the wall's foot or stop up to 10 px short of it.
- **N4c, the hermit's tower, review and hand draw round (2026-12-22):** by someone who did not draw it; map,
  collision, spots and `stage` layer unchanged. The player was walked against every curved edge in the game.
  Review: `art-source/build/review/n4c-tower.png` (`review_n4c.py`, before and after) and `n4c-tower-ingame.png`.
  - **Shell:** the wall's courses run on to its sides, with only a line of shade at the edge (was a flat dark
    patch). The front edges are squarer than an ellipse: feet stood on the wall top at the lowest corners
    (up to 5 px), now at most 1. Each case throws a shade to its right, so none floats.
  - **Bedroom:** boards inside a stone curb, and the wall to wall rug is now a round one, 88x52, before the bed.
    The quilt lost its red, bright blue and most of its marks.
  - **Hall:** a rush mat with husks and two feathers under the perch fills the right side.
  - **Pieces redrawn:** `planter-long` (each herb its own shape, no more balls), both herb strings (three and two
    large bunches, was five and three), the scrolls, egg, letters, spectacles, spoons and leaf mould sack that did
    not read at 8x, the globe's meridian, the `cauldron`'s steam, the perch's bark, `night-table` without its loose leg.
  - **Furniture corner:** the starry chair stood over the orb lamp. The new `star-cushion` 16x16 and the rug roll
    lie in front of the lamp and the stand instead.
  - **Light:** a brass lantern on the perch (its bell before) and one on the `toadstool-log` by the way out (the
    taller toadstool before); wider pools for the counter, tall shelf, book table and bedroom candles. A window in a
    plan may end with the rows its day patch lies lower: the study's now falls on the boards, not on the bookcase.
  - **Open:** the last step of the way out, the study's globe and the plant room's right wall stay dim after dark.
    In the corners feet still stop up to 10 px short of the wall, which reads as standing on the curb.
- **N3g, Maren's room inside (2026-12-22):** map `mine-room` draws with the dwarf set; map, collision and
  spots unchanged. Review: `art-source/build/review/n3g-maren.png` (`review_n3g.py maren`) and
  `n3g-n6b-ingame.png` (day and night). Not yet reviewed by someone who did not draw it.
  - **Shell:** the forge's bare rock and worn floor in a new look `c`: rounded corners as the nook, but no
    vault, because the room's stepped walls would tear it. No window, no pilasters.
  - **Pieces** (`dwarf/hand_maren.py`, packed by `export.py dwarf`, no existing cell changed): `bed-maren` and
    `table-maren` (laid for one, a stool, the book she counts in) 32x40, `chest-maren`, `water-butt`,
    `practice-post` and `lifting-stones` (chalked one, two, three) 16x32, `sword-rack` 48x40 (one slot empty),
    `chalk-tally` 32x32, `rug-maren` 48x32 (sage and cream points, hers alone), `mat-woven` 64x32. The stove and
    larder are the set's `kstove` and `klarder`.
  - **Light:** `crag-lantern` 16x32 twice, on the two rock steps, one of them by the mat (radius 6), and one
    dwarf wall lamp. The middle of the floor and the way out stay dim after dark.
- **N6b, Marl's tent inside (2026-12-22):** map `quarry-tent` draws with a new set `tent`; map, collision and
  spots unchanged. Review: `art-source/build/review/n6b-tent.png` (`review_n3g.py tent`) and
  `n3g-n6b-ingame.png`. Not yet reviewed by someone who did not draw it.
  - **Shell:** `tent-shell` 192x208, one picture (`shell`, as the tower's), so the gable and the slanting back
    run across the map's square steps. Cream canvas on dry stone, poles crossed and lashed at the ridge, flaps
    tied back, a trodden earth floor. The day behind the canvas is painted in, brightest at the peak.
  - **Pieces** (`tent/hand_tent.py`, packed by `export.py tent`): `named-stones` 32x40 (six, each different,
    over its tag), `bed-marl` 32x40, `tent-stove` 16x64 (its pipe leaves through a leather collar),
    `chisel-stand`, `tool-crate` and `tent-crocks` 16x32, `tent-table` 32x32, `rug-marl` 32x32 (felt in courses
    of blocks, one rust), `tent-lantern` 16x32.
  - **Light:** the one lantern, radius 8. The stove's fire throws none: a second pool inside the lantern's
    washed the canvas out.
  - **Exporter:** `export.py` needs a set name, or `all`; anything else stops with the usage line.
- **N5a, the beach elf's cottage inside (2026-12-22):** map `beach-elf-house` draws with a new set `shore`; map,
  collision and spots unchanged. Seen in the browser by day and night. Not yet reviewed by someone who did not
  draw it. Review: `art-source/build/review/n5a-elf.png` (`shore/review_n5a.py`: beside the healer's house, the
  outside and the tent) and `n5a-elf-ingame.png`.
  - **Shell** (`shore/shell.py`): `elf-shell` 224x256, one picture (`shell`, as the tower's). The healer's ribs,
    round arches and rim, bleached; reed screens woven between the ribs, as outside; pale deck boards; sand
    drifted into the front corners and trodden in at the door.
  - **Pieces** (`shore/hand_shore.py`, packed by `export.py shore`, no other sheet changed): `pin-display` 32x48
    (a carved gull on top), `pin-counter` 64x32, `finds-shelf` 16x56 (an inland pebble under a glass bell, another
    with its own card, then sea finds), `cup-table` 32x40 (the one cup, the kettle, the gull book), `bed-thalwen`
    32x50, `sea-chests` 32x48 (one strapped, the trunk open with two cups in straw and one empty nest, the rope).
    Hung: `window` 18x28 and its night picture (the outside's oval leaf window, the sea in it), `gull-names`
    18x26, `shell-string` 20x20.
  - **Her covering:** `mat-seagrass` 64x32, plaited sea grass in tide lines, used by nobody else.
  - **Light:** `glass-float` 24x32, the main lamp, `shell-lamp` 12x22 twice and `door-float` 16x24 by the way out,
    by `pools`. The float's pool lies lower than the ball, over the room, so the bed and the chests can be read.
  - **Judgement calls:** the map has no stove or sink, so a kettle on a spirit flame stands on the table. The pin
    stall's name tag hides, as F1 does. The day patch under the windows is the game's own warm one; the cool
    light is only in the panes.
  - **Open:** where the curve cuts a tile, feet stand a few px over the wall's foot or stop short of it.
- **N7a, the greenhouse, the farm cave and two lanterns (2026-12-22):** maps `greenhouse` and `farm-cave` draw with new
  sets `glass` and `cave`; maps, collision and spots unchanged. Seen in the browser by day and night. Not yet reviewed
  by someone who did not draw it. Review: `art-source/build/review/n7a-greenhouse.png` and `n7a-cave.png`
  (`glasshouse/review_n7a.py`), `n7a-ingame.png` (`scripts/playtest/glasshouse-cave-look.mjs`).
  - **Above the map's edge:** both maps keep one row of back wall. A plan's `over` gives the rows a second picture,
    `<shell>-over`, rises above the map; the camera shows them too. The greenhouse has four, the cave two.
  - **Greenhouse** (`glasshouse/hand_glasshouse.py`, `export.py glasshouse`): the outside turned round, a gable of glass
    in iron on a low stone base, with the fan window. Flags along the walls, a worn brick walk round the bed and to
    the door, a stone kerb, iron grilles over the old water channel. The soil lies between the dry and the wet dug
    square in tone. Pieces, on solid tiles only: `fern-pots` 32x40, `pot-shelf` 64x48, `stone-trough` 48x40 (its spout
    still runs), `tool-hooks` 32x40.
  - **The old detail:** a flag before the bed's back edge carries a worn sprig of three leaves growing out of a road, and
    the trough has the same leaves.
  - **Every season:** behind the glass are only haze and bare far hills. No snow on the glass in winter: that needs a
    second picture chosen by season, which no interior has.
  - **Daylight** is painted into the floor (`dayPainted` in the set), so no day patch lies on it; by night it reads as
    moonlight. `window-wall-night` puts the moon and stars behind the panes. Lamps: `house-lamp` from the eaves
    (radius 11) and `door-lamp` by the way out (7).
  - **Window night pictures** now lie only over the standing pieces a plan sets before the window, as the day glass does.
  - **Farm cave** (`cave/hand_cave.py`, `export.py cave`): warm brown boulders, roots through the ceiling, a dry floor
    trodden pale, a fan of day at the way out. The row the map blocks is a natural ledge: bare under two roosts of
    sleeping bats (`bat-roost` 32x24) for the fruit bats, carrying six `mushroom-box` 16x24 and the dehydrator for the
    mushrooms. A ready box shows the mushroom that is in it. One `cave-lantern` 16x32 on a root, radius 7. The boxes'
    and the dehydrator's name tags hide, as F1 does.
  - **Barn and coop:** `lantern` 16x32 in the farm set (oak frame, horn panes, tin cap) on the tie beam, nearer the
    middle at the largest tier (`lanterns` in `farm-interiors.json`); its pool lies over the floor. No existing cell
    changed.
  - **Open:** the far corners of the largest barn and coop, and the greenhouse's side walks, stay dim after dark. The
    fan of day in the cave is painted, so it is there at night too. The two bat roosts are the same picture.
- **N8, three rooms' review and hand draw round (2026-12-22):** Maren's room, Marl's tent and Thalwen's cottage, by
  someone who did not draw them; maps, collision and spots unchanged. The player was walked against every wall in the
  game. Review: `art-source/build/review/n8-rooms.png` (`review_n8.py`, before and after) and `n8-ingame.png`.
  - **Maren, pieces:** the `practice-post` is a trunk with a rope pad, two pegs and splayed feet (was coils from top to
    bottom); the `lifting-stones` stand clear of each other in a row going back; the `chalk-tally` is softer, its older
    row half rubbed out; two footprints on the mat replace the round blobs; plate and shield lost stray outline points.
  - **Maren, light:** a candle stub on the `sword-rack` lights the swords and the tally, a third `crag-lantern` the way
    out, and the lanterns reach radius 7, so the middle of the floor can be read.
  - **Tent:** `rug-marl` is rust felt with cream running stitch, no longer grey blocks that read as paving. The mallet
    and square lie in a low `tool-crate`, clear of the bed's foot. The canvas patch hangs free of the crocks. The path
    on the earth runs from the door to the bed, the shelf and the stove. The wood under the crocks is redrawn.
    `flap-candle` 16x24 (new) lights the way out.
  - **Cottage, shell:** calmer reeds (one line a reed, the light only in short stretches); the boards a step darker, so
    her pale things stand off them; grain, knots and splits that differ board by board. The front edge is squarer: feet
    stood up to 6 px over the wall, now at most 2.
  - **Cottage, pieces:** the one cup is larger and sea blue, the two packed cups wear the same glaze, the empty nest is dark.
  - **Cottage, light:** `patchTint` on a set (`interior-rooms.json`) colours the day patch under its windows; only `shore` has
    one, a cool blue.
  - **Open:** the larder's corner in Maren's room, the tent's two front corners and the cottage's front corners stay
    dim after dark. The tools in the crate are hard to name at 1x. In Maren's lower right corner feet touch the rim's
    inner edge.
- **N7b, the greenhouse, the farm cave and the lanterns, review and hand draw round (2026-12-22):** by someone who did not
  draw them; maps, collision and spots unchanged. Review: `art-source/build/review/n7b-rooms.png`
  (`glasshouse/review_n7b.py`, before and after) and `n7b-ingame.png` (`scripts/playtest/glasshouse-cave-look.mjs`).
  - **Day and night on a whole shell:** `<shell>-day` and `<shell>-night` are pictures of only what the light changes, laid
    under the dug soil and shown with the windows' light (`drawShellLight` in `farm-draw.ts`). The daylight is no longer in
    the shell, so no sun lies on the floor after dark.
  - **Greenhouse:** the side and front walls are now glass on a low coping, with an iron sill, bars and rail (were stone and
    iron); their panes darken at night. Sunlight on the bare soil is half as strong, so it does not look like a dug square,
    and dug soil never changes colour under it. The back wall and every piece are as they were.
  - **Cave:** a ragged trodden way forks from the door to the ledge and the dehydrator (was a pale oval); the day at the way
    out has a soft edge and goes at night. Two different roosts of grey bats with brown faces, wings folded, hang from a root
    (`bat-roost`, `bat-roost-b`). The boxes are 14 px wide, lower and darker, in two looks (`mushroom-box-b`).
  - **Barn and coop:** the lantern's pool grows with the room: radius 10, 13, 15 in the barn and 7, 10, 14 in the coop, so
    animals at the far ends keep their colours.
  - **In use:** a ready box and the dehydrator (load, done, empty) were worked with Action in the game.
  - **Night glass of every plan (N7a's change):** nine rooms compared by picture at 22:00 before and after commit 691d7737
    (`n7b-nights.png`): general store, inn, library, farm house, forge, fisher's hut and gardener's burrow have no changed
    pixel, the healer 2; in the hermit's tower 26 screen pixels where the bedroom's bedpost and shelf meet the window.
  - **Open:** the greenhouse's side walks and the lower corners of its bed stay dim after dark (crops were looked at in the
    upper left of the bed only). A box without a ready mushroom is still a plain small tray at 1x.

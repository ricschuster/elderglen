# 140 Farm animal pass

Status: **rulings settled with the owner, 2026-12-19f.** A1 to A5 built (A2 and A3 art 2026-12-19, A1, A4 and A5 2026-12-20). `PRIORITIES.md` item 6b.
Changes the care rules of note 23 (the per-animal Let out goes, the animal gate comes in).

## What there is today

- `src/scenes/art-animals.ts`: one still frame per species painted from letter grids in code,
  all young share one chick (`animal-baby`). The horse (`steed`) is in the same file.
- Inside the coop and barn the animals stand on fixed slots (`animalSlots`).
- Let out is a button per animal in the coop or barn menu (`letOut`, `bringIn`). A let out animal
  is not drawn anywhere: the farm map shows nothing. The building picture shows its gate open while
  any animal is out (`buildingOpen`, note 137 ruling 4).
- The farmstead yard (note 138, forest x 95 to 107, y 23 to 28) is built and fenced, with no cows.

## Rulings (owner, 2026-12-19f)

1. **Sizes (Stardew, from memory, SC-253).** Coop animals (chicken, duck, rabbit) in 16 by 16
   cells; barn animals (cow, goat, sheep, pig) in 32 by 32 cells, the body about 26 to 30 px long.
   Young in the same cell as their adult, drawn smaller.
2. **Poses (Stardew, from memory, SC-253).** A walk of 4 frames facing down, right and up (left is
   the right frames mirrored), a head-down graze or eat, and a lying sleep. The sheep also has a
   shorn coat for the days after its wool is taken.
3. **Young and coats (Stardew, from memory, SC-254).** Every species gets its own young (same pose
   set). Chickens and cows come in white or brown; the other species have one coat. Proposed: the
   coat is picked at random when the animal is bought or hatched and saved on it. Stardew's blue
   chicken and the secret animals stay out (note 23).
4. **The animal gate (Stardew, from memory, SC-255).** Each coop and barn has one gate state, open
   or shut, saved per building. Using the animal gate on the building's outside opens or shuts it.
   The per-animal Let out and Bring in buttons go. With the gate open, on a fair day from spring to
   fall (the same weather and season rules as `letOutProblem` today), every animal walks out on its
   own in the morning.
5. **Evening.** From about 6 pm every animal that is out walks back in on its own. Note 23's
   sleeps-outside cost (mood and the next day's product) then only hits an animal shut out by the
   player or unable to reach the gate. Stardew's evening rule is unchecked (SC-255).
6. **Roaming (Stardew, from memory, SC-255).** Out animals wander the whole farm map. Fences,
   buildings, placed things, water and crops block them, so they never trample or eat a crop. Being
   out counts as grazed (`grazed`), as today, until grass tiles exist (note 23 open item).
7. **Farmstead cows (note 138).** Two cows, one white and one brown, walk, graze and rest in the
   farmstead yard by day. They are in the byre by night, in rain and in winter (not drawn). They
   belong to the keeper: no menu, no products, not in the save.
8. **Udders (owner, 2026-12-20).** Cow and goat udders are drawn clearly bigger and always the
   same size (Stardew, from memory, SC-256): no milk-ready look and no extra sheets.
9. **Coat on buying (Stardew, saved Cow and Chicken pages; owner, 2026-12-20).** Random, half white
   and half brown. The coat is named while the player picks the building, before paying, so
   cancelling and trying again rolls anew. This settles the proposal in ruling 3 for bought animals.
10. **Morning walk out (Stardew, from the reference shots; owner, 2026-12-20).** With the gate open
    on a fair day the animals come out one after another over the first game hour, from 6 am.
11. **Animals block the player (owner, 2026-12-20).** A farm animal is solid to the player where it
    stands, indoors and out, and so is the pet. Pushing against one for a moment moves it aside.
    With nowhere to go it lets the player through, so no one is trapped (proposed, not objected).
    An animal never steps onto a player's tile. Stardew unchecked.

## Proposed with the rulings (not objected)

- **Indoors:** animals wander the coop or barn floor by day and sleep at night, instead of the
  fixed slots. The slots stay as each animal's sleeping spot, so the product and feeding code is
  unchanged.
- **Moving:** a slow walk (about the pet's 22 px a second), a pause or graze between walks, tile
  paths on the walk grid. Wandering is drawing only: it runs in the scene, not in the saved state,
  as the pet does (`farm-pet.ts`). Where an animal stands outside is not saved; on load an out
  animal starts near its building's gate.
- **Petting outside:** an out animal can be petted where it stands, as indoors.
- **The gate picture:** `buildingOpen` follows the gate state, not "any animal out".
- **A shut gate with animals out:** they stay out and sleep outside (note 23); they never walk
  through a shut gate. Rain that starts mid-day sends them home early (proposed; Stardew unchecked).
- **Two players (M4):** the gate is shared farm state; wandering runs on the host.
- **Save change:** the old per-animal `outside` flag maps to the gate (open if any animal of the
  building was out) and then only means "out right now".
- **The horse is not in this pass.** It keeps its stand-in until its own item (note 137 F3tb size).

## Reference shots (2026-12-19f)

Taken by Claude from the Seppal save (spring 18, year 4, sunny) with the animal doors set open
and one young per species set by editing a copy of the save; the save was restored from
`~/stardew-backup-Seppal_355928575-2026-12-19f` after. 261 frames at 4x zoom, one every 3 s, 6 am
to 11:50 pm, in the git-ignored `docs/reference/stardew/screenshots/animals/` (`day_0000` to
`day_0260`): the farm by day, the coop from about 9:50 pm, the barn from about 11:40 pm. Study
only, no sampled pixels.

What the frames show (they feed SC-253 to SC-255):

- With the doors open at the start of the day, the animals were already out by 6:10 am and kept
  walking out over the first hour.
- By afternoon they were spread wide over the open farm, well away from their buildings.
- At 5:40 pm most were still out; by 6:10 pm nearly all were back inside, with one or two
  stragglers until about 7:20 pm. Whether they walk in or vanish is not clear at one frame per 30
  game minutes.
- At night they lie or stand at loose spots across the floor (not in a row at the feeding bench),
  many with a sleep bubble.
- Sizes and poses are to be measured from the frames in steps A2 and A3.

## Art method (memories: references first, shape pass, hand marks round)

1. Reference shots of Stardew's farm animals from the owner's save (method in
   `docs/stardew-rules.md`: driven by xdotool, git-ignored folder), study only, no sampled pixels.
2. Sheets in `art-source/animals/`, one PNG per species and coat (young in the same sheet), seeded,
   then a shape pass, an independent review with fixes, and the hand placed marks round, in two
   batches: coop (chicken, duck, rabbit) and barn (cow, goat, sheep, pig). Coats are recolours of a
   ramp, kept in `src/content/animal-coats.json` like the pet's.
3. Review images show each animal beside a person and with the game's ground shadow.

## Build packages (one item each, Sonnet, medium)

- **A1 rules:** gate state, morning walk out, dusk walk in, menu buttons gone, save change, tests.
- **A2 art, coop batch** and **A3 art, barn batch** (the method above, with the owner's look after
  each).
- **A4 hook-up:** sheets exported (`npm run art:export`), walk and graze frames in game, wandering
  indoors and on the farm with paths around crops, petting outside, the gate picture.
- **A5 farmstead cows:** yard wandering, byre hide by night, rain and winter.

## Open

- The coat of a hatched chick: random (ruling 3) or by the egg. Stardew goes by the egg's colour
  (saved Chicken page), but Elderglen has no brown egg. Random until the owner says otherwise.

## Built: A2a coop seed (2026-12-19)

- **Files:** `art-source/animals/animal-seed.py` (seed, `FROZEN = False`; set True after the shape
  pass), `art-source/animals/review.py`, six indexed sheets `chicken.png`, `chicken-young.png`,
  `duck.png`, `duck-young.png`, `rabbit.png`, `rabbit-young.png` (64 by 80), and
  `src/content/animal-coats.json`. Review image: `art-source/build/review/a2-coop-seed.png` (git-ignored).
  No export and no game hook-up yet (package A4).
- **Layout (every sheet, 16 by 16 cells):** row 0 walk down 0 to 3; row 1 walk right 0 to 3 (left is
  the mirror); row 2 walk up 0 to 3; row 3 graze down 0, graze down 1, graze right 0, graze right 1;
  row 4 sleep 0, sleep 1 (swells 1 px), two spare cells. Walk frames 0 and 2 stand, 1 and 3 step
  (chicken and duck drop the body 1 row, the rabbit hops up 1 row). Feet on row 15 when standing.
- **Colour:** main feather or fur on the `wool` ramp; fixed: eyes, beaks and feet (amber, gold),
  combs and wattles (fruit), the drake's green head (leaf), white parts (linen), rabbit ears and
  nose (blossom).
- **Coats:** chicken `#ece6d6` (white) and `#9a5a32` (brown); duck `#a89070` (mallard brown, green
  head fixed); rabbit `#9a8670` (grey-brown, my pick). The young have their own keys
  (`chicken-young`, `duck-young`, `rabbit-young`: chick yellow or brown, duckling yellow, bunny
  light grey-brown), so a chick is not the adult's colour.
- **Weak spots for the shape pass:** the adult graze right frames (head and neck pasted over the
  chest, body shifted 1 px left, tail loses a column); the rabbit graze right (head ellipse and ears
  read as a lump); graze down frames (head shifted onto the body, no neck); the sleep mounds (plain
  ellipses, head tuck and wing not drawn, breathing is only the top edge); the young are
  ellipse built, so round and generic, the chick and duckling differ only by beak; the rabbit side
  view (ears, white tail sticking out of the cell edge, hind leg); the up views (tails are a few
  pixels, the duck and chicken back look like the front without a face); the walk legs (only a
  step swap, no real stride); outlines are the main ramp's darkest step, so beaks and comb have
  no dark edge.

## Built: A2b coop shape pass (2026-12-19)

- **Files:** the six sheets in `art-source/animals/` redrawn by hand with `px` (grids typed per
  cell, judged at 8x), now the source; `animal-seed.py` is `FROZEN = True` and refuses to run.
  `review.py` writes `art-source/build/review/a2-coop-shape.png` (name as an optional argument)
  and has a new row: the person, the approved cat and dog, then every adult and young (down and
  right) at 4x on the game's ground shadow. Layout, coats and the `wool` ramp rule unchanged.
- **Chicken:** plump three-quarter body with the top of the back lit, tail feathers up at the back,
  serrated comb, beak and wattle with dark edges. Side walk has contact and passing frames (legs
  apart, then together with the body up 1 px). Back view: head behind, tail fan rising in front.
  Graze: neck and head down to the ground, beak 1 px lower in frame 1 (peck); sleep: a sitting
  mound, head drawn into the shoulders.
- **Duck:** low body wider than tall, green head, white neck ring, flat orange bill with dark edges
  (wide from the front, long from the side), tail up, dark curl on the back view. Graze: head
  down dabbling (bill into the grass in frame 1); sleep: low body with the head turned back on it.
- **Rabbit:** crouched round body with haunch and thigh line, short front paw, long upright ears
  with pink insides, white scut. Side walk is a hop: crouch, stretch in the air, land on the front
  paws with the haunch up, crouch. Down and up views: a bun with the head on top, no legs, hopping
  up 2 and 1 px. Graze: head down, ears laid back; sleep: a loaf with the ears flat.
- **Young:** chick (round fluff, tiny beak), duckling (wider, flat bill, longer low side body with a
  tail point), kit (round bun, big ears, no legs). Told apart at 1x in the review row.
- **Weak spots for the independent review:** the chicken side wing is a plain panel; the duck back
  view is a broad flat block; the rabbit side frames are ellipse built under the hand details, so
  the hop's stretch frame is thin; the young walk is a body bob with foot changes, not a stride, and
  the kit's walk is only a bounce; the young graze side frames (head pasted low at the front) and
  the young sleep frames are still ellipse built; outlines are the coat's darkest step everywhere
  (like the pets), so the brown chicken's outline is warm; `px lint` lists 350 outline pixels not
  on step 0 or 1 (feet, beaks and white marks touching transparency), left on purpose.

## Built: A2c coop review (2026-12-19)

Independent review of the six A2b sheets, crop by crop at 8x and as a player sees them at 4x
beside the person and the pets. Review image: `art-source/build/review/a2-coop-review.png`.

- **Findings, worst first:**
  1. Kit (`rabbit-young`): its walk rows were as big as the adult rabbit (a 10 by 11 square
     block, 14 px tall with the ears) and boxy, with a hard dark line across the body; it did
     not read as young at 4x, and its graze and sleep frames were much smaller, so the size
     popped between poses.
  2. Chick and duckling read alike: both yellow, both a long low body with a pointed tail in the
     side view (a toy duck shape); only the bill told them apart.
  3. Young sleep frame 1 (chick and duckling): the 1 px swell copied a dark outline row into the
     body, so the breathing frame showed a dark hole.
  4. Rabbit graze down: loose outline pixels beside and under the head (paws drawn as single dark
     dots); frame 1 had a dark band across the face. Kit graze down read as a bat face.
  5. Rabbit and kit sleep: a 1 px outline notch under the tail and a stray bump under the belly;
     the loaf stood 1 px above the cell floor.
  6. Chicken graze right: the head ran to the last column, so the comb had no outline on its
     right side.
  7. Left for the hand marks round (not fixed): the chicken side wing is a plain rounded panel;
     the chicken back view reads a little like a shield or bag; the duck back speculum is a
     blob; the young graze down frames (head under a wide body) look like a mushroom cap at 8x,
     fine at 1x; the kit graze right is a little smaller than its walk side; the rabbit side
     hop frame 1 has busy dark ear pixels.
- **Fixed with `px`:** the kit's walk rows redrawn at young size (8 px wide head, 10 px body,
  short 3 px ears, 11 px tall: about two thirds of the adult), front and back as a pear shaped
  bun with the hop raised 1 px, side as a gathered crouch, stretch, crouch, landing; kit graze
  down redrawn as a rounded back hump with the lowered head in front and the ears laid back. The
  chick's side walk, graze right and sleep redrawn round (ball body, small head, 1 px beak, soft
  `wool` 2 wing in place of the dark panel), so the chick is a round ball and the duckling keeps
  the long low body and flat bill. Duckling sleep frame 1 rebuilt as frame 0 with one body row
  added. Rabbit graze down given a solid base (haunches either side of the head) on the cell
  floor; rabbit and kit sleep moved down to the floor with the notch and bump closed. Chicken
  graze right moved 1 px left and the comb outlined.
- **Left for the hand marks round:** eyes (closed eye on the chick sleep is a 2 px `wool` 1
  dash), highlights on the top left of every body (the rabbit and kit bodies are flat `wool` 3),
  feather marks on the chicken wing and duck back, fur marks on the rabbit haunch, the items in
  finding 7. Cell size, layout, coat ramp and outline rule unchanged; `px lint` outline counts
  are informational as before (feet, beaks, white marks on transparency).

## Built: A2d coop hand marks (2026-12-19)

Hand marks round on the six coop sheets, with the shape fixes left from A2c done first, all with
`px` (placed pixel by pixel, no generated noise). Review image:
`art-source/build/review/a2-coop-marks.png`. Cell size, layout, coat ramp, fixed part colours,
feet on the bottom row and the outline rule unchanged; `px lint` passes on all six (outline counts
informational, close to A2c's).

- **Shape fixes:**
  - Chicken back view: the shield shaped tail block is gone. The tail now rises in feathers on
    the right of the back with a rib down its middle, the head and comb show over the left
    shoulder (the hen glances aside), and the folded wings show as curved lines on both sides.
  - Duck back view: a rounded top under the green head and white ring, folded wings as panels on
    both sides, a lit back between them and a small green tail curl over a dark tail point. An
    earlier V of wing lines read as a face and was dropped.
  - Duck graze: front view is the raised rump with the head lowered under it, the bill on the
    ground; frame 1 tips the tail up and wags it, the ring hides and the bill presses in. Side
    view tilts the body from a raised tail down to the head, the bill on the ground, frame 1
    steeper with the head lower. The duckling side graze got the same tilt and a head set off by
    an outline.
  - Rabbit side hop frame 1 (the stretch): redrawn with a full body (5 rows deep), one clean ear
    laid back, the hind legs stretched back and the forelegs reaching forward.
  - Young graze down (chick, duckling): a rounded back hump with the lowered head in front of it,
    the beak or bill on the ground and the feet either side, so no stem under a cap.
- **Marks placed, kept the same frame to frame (walk frames 1 and 3 carry them 1 px up):**
  the lit steps on the top left of every body (`wool` 4, one `wool` 5 pixel on the head and back of
  the chicken, duck, chick and duckling), a `wool` 2 shade on the lower right, the chicken wing
  lit along its top with feather splits along the primaries, the duck wing lit top left with
  feather splits, rabbit and kit haunch lights with one fur stroke each, cheek lights on the
  rabbit and kit fronts, the chest light under the chicken wattle and the duck's chest. Closed
  sleep eyes are now a 2 px dark dash on all six (chick and duckling were `wool` 1, the duck and
  rabbit had none showing). The scuts were already white and stay.
- **Weak spots for the owner's look:**
  - The chicken back is a three-quarter glance, not a straight back; if it should be square on,
    it needs another try (every square-on draft here read as a shield or a heart).
  - On the white chicken the marks are faint (the light ramp compresses); they show on brown.
  - The duck back tail curl is two pixels and reads as a dot at 1x.
  - The young sleep frames (duckling especially) are still small and plain; the kit graze down
    is the A2c drawing with only a light added.
  - Duck and duckling graze down still sit a head under a dome; it reads at 1x, less so at 8x.

## Owner's look: coop batch approved (2026-12-19f)

The owner looked at `a2-coop-marks.png` and the two animated previews (`a2-coop-anim.gif`, every
pose in place; `a2-coop-walk.gif`, walking across at 22 px a second) and approved the coop batch
as drawn. A2 is done. The preview frame times (160 ms and 100 ms) are placeholders for A4.

## Built: A3a barn seed (2026-12-19)

- **Files:** `art-source/animals/barn-seed.py` (seed, `FROZEN = False`; set True after the shape
  pass), nine indexed sheets `cow.png`, `cow-young.png`, `goat.png`, `goat-young.png`, `sheep.png`,
  `sheep-young.png`, `sheep-shorn.png`, `pig.png`, `pig-young.png` (128 by 160), coat keys in
  `src/content/animal-coats.json`. `review.py` takes `--batch coop|barn` (default coop, coop output
  unchanged) and writes `art-source/build/review/a3-barn-seed.png`; the new `preview.py --batch
  coop|barn` writes `a3-barn-anim.gif` (every sheet and pose cycling in place, 160 ms) and
  `a3-barn-walk.gif` (each sheet walking across at 22 px a second, 100 ms frames). All git-ignored.
  No export and no game hook-up yet (package A4).
- **Layout (every sheet, 32 by 32 cells):** as the coop: row 0 walk down 0 to 3, row 1 walk right,
  row 2 walk up, row 3 graze down 0 and 1 then graze right 0 and 1, row 4 sleep 0 and 1 (the top
  edge swells 1 px, the belly stays), two spare cells. Walk frames 0 and 2 stand, 1 and 3 step:
  diagonal leg pairs swing 3 px (2 px for the young) and the forward legs lift 1 row (front view:
  one front leg lifts 1 row). Hooves and feet on row 31 when standing.
- **Sizes (side view, tail to nose):** cow body 22 wide, about 29 long, back at row 9, legs 10 rows;
  pig body 22 wide, about 28 long, low (back at row 15, legs 6 rows); sheep wool mass 20 wide, about
  27 long, 22 rows tall; goat body 18 wide, about 26 long, legs 11 rows, head up at row 8; shorn
  sheep the sheep's frame with a thin body (16 by 9) and no wool. Young about 16 to 19 long (calf
  and lamb 19, kid 17, piglet 17), drawn by the same code and the same body numbers in every pose,
  so they keep their size in graze and sleep.
- **Colour:** the main coat on the `wool` ramp. Fixed, with a `hair` 0 edge: hooves (`hair` 1),
  eyes, noses and muzzles (`blossom`, goat `linen`), cow horns and goat horns and beard (`linen`),
  the udder (`blossom`), pig snout and inner ears (`blossom`), the sheep's cream face (`linen`) and
  dark legs (`hair` 2, far legs `hair` 1). No cow patches (plain coat on purpose).
- **Coats:** cow `#ece6d6` and `#8a5a3a`, cow-young `#f0e8d8` and `#a06c48`; goat `#d8cdb8`,
  goat-young `#e6dcc8`; sheep `#e8e2d2`, sheep-young `#f0ead8`, sheep-shorn `#d4b8aa`; pig
  `#e8a4a4`, pig-young `#f2b8b4`. My picks; the owner may change them.
- **Study:** Stardew barn animals on the yard frames (goat, pig, spotted cow) were cropped into the
  review row; no sheep was visible in the saved frames, so the sheep has no reference crop.
- **Weak spots for the shape pass:** the cow side head is a bump on the shoulder with no neck line,
  muzzle or jaw; heads in general are ellipse unions, the goat head and horns and the pig ear are
  a few pixels; the udder is a 2 by 3 pink block; the walk legs are straight lines with a lean, the
  far legs a flat darker colour, stride frames look spindly (goat and young worst); the front
  views are a chest ellipse and a head ellipse on two pillars (no shoulders, no hind legs hint),
  the young front views are very small; the back views are a blob with a tail line, the cow tail
  is a plain strip, goat and pig rumps barely differ from the front; graze right heads are pasted
  low (sheep and goat necks are lumps), graze down moves the head onto the legs; the sleep poses
  are flat mounds with a small head and one folded hoof, no folded legs; the sheep's wool is a
  five ellipse cloud with only two highlight pixels, the shorn sheep body is a plain rectangle and
  its ear reads as a dark wedge; the dark sheep legs are very dark against the cream (a large
  share of the sheet); outlines are the coat's darkest step on the body, `hair` 0 on fixed parts;
  `px lint` lists outline pixels not step 0 or 1 where fixed parts touch the coat (cow 176, sheep
  80, pig 80).

## Built: A3b-1 cow and goat shape pass (2026-12-19)

- **Files:** `cow.png`, `cow-young.png`, `goat.png`, `goat-young.png` in `art-source/animals/`
  redrawn by hand (char grids per pose written through `px`, judged at 8x and at 4x in the
  review), now the source for these four sheets. `barn-seed.py` stays `FROZEN = False` until the
  sheep and pig pass (A3b-2) is done. Review image: `art-source/build/review/a3-barn-shape.png`;
  `preview.py --batch barn` rebuilt the walk and pose GIFs. Layout, cell size, coats and the
  `wool` ramp rule unchanged.
- **Sizes:** cow back at row 11, body 14 rows deep (rows 11 to 24), legs 7 rows (25 to 31), rump
  to nose 29 px (the tail hangs 2 px behind); goat back sloping from row 14 (rump) to row 13 (withers), body 10 rows deep,
  legs 8 rows, 3 px wide, rump to nose 26 px; calf and kid body 10 rows deep, legs 8 rows, about
  19 px rump to nose, head about 8 by 8 (big for the body). Hooves on row 31 in every standing
  frame.
- **Cow:** deep barrel with a straight back, hip bones and withers lit, thigh and shoulder lines,
  a dip behind the poll, ear flap, eye, horn nubs, broad pink muzzle with a nostril and a jaw
  shade; tail hangs clear of the rump with a dark tuft; udder between the legs. Legs taper with a
  hock on the hind leg, far legs on `wool` 2 with their own outline. Stride frames: diagonal
  pairs, the forward pair bent and lifted 1 row, the back pair stretched.
- **Front and back views:** front is the face (horns, sideways ears, eyes, broad muzzle) over a
  rounded chest with the back showing above, short leg stubs below, hind hooves peeking between;
  one front leg lifts in frames 1 and 3. Back is a rump with hip bumps, a tail down the middle
  with a tuft, the udder, hind legs with hocks and the head top with horns and ears beyond; one
  hind leg lifts in frames 1 and 3.
- **Graze:** right, the neck reaches down and forward from the shoulder, the head at grass level
  with the muzzle on the ground, frame 1 lowers the jaw 1 px. Down, the head drops in front of the
  chest showing the forehead, horns and ears, 1 px lower in frame 1.
- **Sleep:** a lying body on the cell floor, a folded hind leg drawn as a haunch oval with the
  hoof poking forward, the folded front leg under the chest with its hoof out, head up on the
  neck with a closed eye. Frame 1 lifts the back 1 px by repeating an inside row (no outline row
  copied).
- **Goat:** lean body, back-swept curved horns, long narrow face with a pale muzzle, beard,
  drooping ear, upright tail. Front view: short horn prongs, narrow face and beard; back view:
  the upright tail on the rump. Graze right: the horns lie back along the neck.
- **Young:** calf and kid share one build (short body, big head, long legs); calf with a broad
  pink muzzle and hanging tail, kid with a narrow face, horn buds, upright tail and no beard.
  Front and back views are drawn at the side view's scale (about 12 px wide body, 8 px head).
- **Weak spots for the independent review:** the cow front head is a long rectangle whose side
  outlines read a little like a frame; the cow and goat graze down poses show a plain block of
  back above the head; the goat graze down eyes look like brows at 8x; the far legs are a plain
  `wool` 2 strip; the cow back tail reads as a bar with a knob; the folded front legs in the
  sleep poses are blocky; walk front and back frames change only one lifted leg (no body sway);
  the young side heads are a simple rounded block, ears a small flap. `px lint`: no palette
  faults; outline pixels not on step 0 or 1 are fixed parts and marks touching the coat edge
  (cow 164, calf 108, goat 90, kid 38), left on purpose.

## Built: A3b-2 sheep and pig shape pass (2026-12-19)

- **Files:** `sheep.png`, `sheep-young.png`, `sheep-shorn.png`, `pig.png`, `pig-young.png` in
  `art-source/animals/` redrawn by hand with the A3b-1 method (char grids per pose through `px`,
  judged at 8x and at 4x in the review), now the source for these five sheets. Review image:
  `art-source/build/review/a3-barn-shape.png`; `preview.py --batch barn` rebuilt the GIFs. Layout,
  cell size, coats and the `wool` ramp rule unchanged; hooves on row 31 in every standing frame.
- **Barn seed frozen:** `barn-seed.py` now has `FROZEN = True` and refuses to run; all nine barn
  sheets carry the shape pass.
- **Sizes:** sheep wool rows 9 to 26, rump to nose 29 px, legs 6 rows below the wool (rows 24 to
  29 under the wool, hooves 30 and 31); shorn sheep body rows 12 to 24, 3 px thinner on each side,
  same head, legs and stride; pig back at row 13, barrel 13 rows deep, legs 4 rows, rump to snout
  31 px; lamb about 20 px, piglet about 17 px, the same scale in every pose.
- **Sheep:** a lumpy cloud with scalloped top, rump and belly edges, nine wool curls (a lit arc
  over a shade); the face and the wool cap poke out at the front, the ear sideways with a
  `blossom` 1 inside. Legs are slim: 1 px of `linen` 2 (far legs `linen` 1) in a `hair` 0 edge,
  in place of the seed's heavy `hair` 2 slabs; the wool hides their tops. Front view: face and
  cap over a broad cloud, leg stubs, the far legs as short peeks; back view: the cloud, a round
  wool tail and the ears out at the sides. Graze right: a wool neck runs down to the head on the
  grass; graze down: the face lowered in front of the chest. Sleep: a lying mound, legs folded
  out of sight, head up with a closed eye, one hoof out.
- **Shorn sheep:** the same skeleton, head and legs as the woolly sheep, a slim body with a rump
  curve, tucked belly and thigh tapers, sparse stubble dots, a small cap left on the head and a
  proper pink-lined ear; its own lying shape (rounded, with a haunch line).
- **Pig:** a long low barrel with a round rump, a curl tail, a floppy ear lying forward over the
  eye, a snout cylinder ending in a flat disc with nostrils, a small eye; stout tapered legs, the
  far legs mostly behind the near ones, so the side reads as two leg pairs. Front view: a big
  face with outward ears and a wide snout disc over the shoulders; back view: round hams with a
  crease, the curl tail on top and the ear tips beyond.
- **Judgement calls:** the sheep legs went cream (`linen`) rather than dark, to sit with the
  cream face; the breathing frame repeats an inside row (`swell`) as in A3b-1; graze heads are
  the side head moved down, not redrawn tilted.
- **Weak spots for the independent review:** the wool curls are evenly spread and read as a
  pattern at 4x; the back views' ears stick straight out sideways; the pig and lamb graze down
  poses show a plain block of back above the head; the shorn back view's head is a dark cap; the
  pig's lying pose is a loaf with the standing head moved down; the front and back walk frames
  change one lifted leg only. `px lint`: no palette faults; outline pixels not on step 0 or 1
  (on transparency plus against fixed parts): sheep 10 + 45, shorn 11 + 57, lamb 20 + 44, pig
  30 + 87, piglet 0 + 45, left on purpose.

## Built: A3c barn review (2026-12-19)

Independent review of the nine A3b sheets, crop by crop at 6x to 10x and as a player sees them
at 4x beside the person and a coop chicken. Review image:
`art-source/build/review/a3-barn-review.png`; `preview.py --batch barn` rebuilt the GIFs.

- **Findings, worst first:**
  1. Cow graze down: the lowered head was a 10 px wide outlined rectangle from horns to muzzle,
     with straight dark sides; under the shoulders it read as a box or a screen, not a face.
  2. Sheep, lamb and shorn back views: the tail was a closed dark ring with a lit centre high on
     the rump (on the shorn sheep right under the head), so it read as a button or an eye. The
     sheep's ears stuck straight out as thin dark sticks with pink (the inside) showing from
     behind; the lamb had a dark zigzag where the head meets the wool; the shorn head was a dark
     cap over a full black neck line.
  3. Calf and kid graze down: the back above the lowered head was a square block (one step of
     rounding at the top), the drawers' "plain block of back".
  4. Woolly sheep sleep: the rump ran along the cell's left edge as a 1 px sawtooth (column 0
     and 1 alternating every row), so it looked clipped and noisy.
  5. Pig and piglet front: the snout's dark lower edge sat on a second dark row (pig: and a third,
     the belly line), so the face read as an open grinning mouth.
  6. Left (shape, not fixed): stride legs are 1 px diagonals against the standing frames' paired
     leg slabs, so legs look thinner in frames 1 and 3 (goat, kid, calf, lamb, shorn worst);
     front and back walks change one lifted leg with no body bob; the cow front face still has
     long straight sides; the goat graze down eyes and horn roots look like brows at 8x; the pig
     sleep is the standing head on a loaf with no legs; the shorn sheep stands tall and lean and
     at 4x is close to a goat in build (same skeleton as the woolly sheep, on purpose).
- **Fixed by hand placed pixels (scratch scripts on the PNGs):** cow graze down head redrawn as
  an hourglass: forehead 10 wide with the eyes up by the horns, cheeks narrowing to 8, a broad
  pink muzzle; frame 1 is the same face 1 px lower. Sheep back: the ring removed (plain wool),
  a short lit tuft at the bottom of the rump, ears as small cream flaps drooping out and down with
  a `hair` 0 edge. Lamb back: the zigzag lightened to `wool` 1 and 2, the ring replaced by the
  same bottom tuft. Shorn back: head lightened, the neck line on `wool` 1, the tail a short
  open topped strip hanging from the back line. Calf and kid graze down tops rounded in two
  steps with lit shoulders. Sheep sleep rump redrawn as three wool scallops of 3 rows. Pig and
  piglet front: the row under the snout set to `wool` 2 (chin shade).
- **Left for the hand marks round (A3d):** the stride leg weight and body bob (finding 6, shape
  but spread over every walk row; a marks pass can thicken the near legs), eyes and highlights,
  wool curl rhythm (still even), the faint sheep rump tuft, the cow sleep haunch oval, far legs
  as plain `wool` 2. Accepted: the shorn coat colour and build (coat is a pick the owner can
  change), the cow side head size.
- **Unchanged:** 32 by 32 cells, layout, the `wool` ramp and fixed part colours, hooves on row 31,
  sizes. `px lint`: no palette faults; outline pixels not on step 0 or 1 (on transparency plus
  against another material): cow 32 + 132, calf 6 + 102, goat 66 + 24, kid 10 + 28, sheep 14 +
  41, lamb 20 + 44, shorn 11 + 57, pig 30 + 87, piglet 0 + 45, all fixed parts and marks at the
  coat edge, left on purpose.

## Built: A3d-1 cow and goat hand marks (2026-12-19)

Hand marks round on `cow.png`, `cow-young.png`, `goat.png` and `goat-young.png`, with the shape
items handed over by A3c done first, all as hand placed pixels (scratch scripts on the PNGs, no
generated noise). Review image: `art-source/build/review/a3-barn-marks.png`; `preview.py --batch
barn` rebuilt the GIFs. Cells, layout, the `wool` ramp, fixed part colours, hooves on row 31 when
standing, the outline rule and sizes unchanged. Sheep, shorn sheep and pig are left for A3d-2.

- **Shape fixes:**
  - Stride legs (walk right frames 1 and 3, all four sheets) redrawn at the standing legs' width
    (near legs 2 px inside their outline on every sheet, far legs 2 px on the cow and 1 px on the
    goat, calf and kid), each with a bend at knee or hock: the lifted pair forward and 1 row up,
    the planted pair stretched back. The cow's udder is kept between them.
  - Front and back walks: frames 1 and 3 lift the body and head 1 px; the planted leg gains a
    row, the lifted leg moves up with the body.
  - Cow front face: the jaw tapers in a step above the muzzle and the muzzle corners are rounded,
    so the sides no longer run straight from brow to chin.
  - Goat graze down: the horn roots are light horn nubs with a dark outer edge (they were dark
    bars over dark dots, which read as brows over eyes); the eyes are 2 px dark marks lower down.
  - Far legs (standing, graze right) now shade one step darker on their back edge (`wool` 1) with
    a darker knee pixel; far and near hooves both carry a dark split pixel in the side views.
- **Marks placed, the same frame to frame (front and back step frames carry them 1 px up):** lit
  `wool` 4 steps under the back on the top left of every body, `wool` 5 on the cow's back ridge,
  hip point and poll and the goat's poll, a `wool` 2 shade on the lower right and along the
  belly; cow hip and shoulder lights and a dewlap fold line; the cow sleep haunch oval is now a
  soft `wool` 1 and 2 line, not a dark ring; a goat and kid flank line; goat beard strands lit at
  the tips and a ring on the horn; a lit edge on the kid's horn buds; cheek lights and a dark
  far cheek on the fronts; closed sleep eyes a 2 px dark dash on all four. Checked on both cow
  coats: the marks show on brown and, fainter, on white (the `wool` 5 back ridge helps there).
- **Weak spots for the owner's look:**
  - Front and back view hooves are not split (a 4 px wide front hoof has no centre column); the
    calf and kid near legs are 1 px inside, so their side hooves are not split either.
  - The cow front still has long dark face sides between the cheek and the chest; only the jaw and
    muzzle were rounded.
  - Marks on the white cow and calf are faint at 1x, as on the white chicken.
  - The goat graze down horns are small light nubs; at 1x they may read as ears.
  - Stride legs cross under the body in frame 3 (far front behind the near front), which hides
    most of the far leg on the cow.
- `px lint`: no palette faults; outline pixels not on step 0 or 1 (on transparency plus against
  another material): cow 33 + 122, calf 6 + 102, goat 72 + 24, kid 16 + 28, fixed parts and marks
  at the coat edge, left on purpose.

## Built: A3d-2 sheep and pig hand marks (2026-12-19)

Hand marks round on `sheep.png`, `sheep-young.png`, `sheep-shorn.png`, `pig.png` and
`pig-young.png`, with the shape items handed over by A3c done first, all as hand placed pixels
(scratch scripts on the PNGs, no generated noise). Review image:
`art-source/build/review/a3-barn-marks.png` (now all nine barn sheets); `preview.py --batch barn`
rebuilt the GIFs. Cells, layout, the `wool` ramp, fixed part colours, hooves on row 31 when
standing, the outline rule and sizes unchanged.

- **Shape fixes:**
  - Stride legs (walk right frames 1 and 3, all five sheets) redrawn at the standing legs' width
    (sheep, lamb and shorn 1 px inside a `hair` 0 edge; pig 2 px, piglet 1 px with 2 px trotters),
    in 2 row steps: the lifted pair forward and 1 row up, the planted pair stretched back.
  - Front and back walks: frames 1 and 3 lift the body and head 1 px, as A3d-1.
  - Pig and piglet sleep: the head lowered 1 row so the chin rests on the ground, a folded front
    leg with its trotter tucked under the chin, the hind leg and trotter under the rump, a haunch
    curve and a belly shade row; the neck seam softened to `wool` 2. The breathing frame swells
    the back by repeating an inside row.
  - Shorn sheep side (walk and graze right): a rounded barrel with a full rump and a level belly
    (the tucked waist and thigh tapers are gone), a short neck step, a rounded wool cap and a
    softer ear edge. Size, legs and pose set unchanged.
  - Piglet snout disc (front walk and graze down) narrowed from 6 to 4 px inside, nostrils at
    its lower corners.
  - Shorn sleep: a folded front leg lying forward with the hoof at its tip.
- **Marks placed, the same frame to frame (front and back step frames carry them 1 px up):**
  sheep and lamb curls fade into `wool` 3 on the lower right and into `wool` 2 along the belly;
  bigger lit clumps and a `wool` 5 back ridge on the top left; two middle curls removed to break
  the rhythm; a lit rump tuft on the side and back views; a darker far cheek on the fronts (the
  face is already the top `linen` step, so the near cheek stays as it is). Shorn: a lit back row
  with `wool` 5 pixels, a lit rump, a haunch line, sparse stubble and a lower right shade. Pig and
  piglet: lit haunch and back, a belly and lower right shade, an ear fold line, a lit tail curl
  pixel, a dark side nostril, neck creases, cheek lights and a darker far cheek on the fronts.
  Closed sleep eyes were already 2 px dark dashes on all five.
- **Weak spots for the owner's look:**
  - The piglet front snout still has a dark rim and can read as an open mouth at 4x.
  - Sheep and lamb marks are faint on the light coat at 1x; the curl fade was done by turning
    lit curl pixels down by region, then hand clumps on top.
  - Shorn graze right keeps the old head and neck; only the body and shoulder were redrawn.
  - Stride legs on the sheep cross under the body in frame 3; the sheep legs stay thin (1 px).
  - Sleep breathing frames take the same marks as frame 0, so a mark can sit 1 row off there.
- `px lint`: no palette faults; outline pixels not on step 0 or 1 (on transparency plus against
  another material): sheep 20 + 41, lamb 20 + 44, shorn 7 + 57, pig 36 + 87, piglet 4 + 44,
  fixed parts and marks at the coat edge, left on purpose.

## Built: A3e-1 sheep fixes after the owner's look (2026-12-20)

The owner looked at `a3-barn-anim.gif`. Two points on the sheep ("sheep eating look like their
heads fell off"; "adult sheep walking up and down: 2 of the legs are disconnected and not moving"),
plus the weak spots listed above. Fixed on `sheep.png`, `sheep-shorn.png` and `sheep-young.png`.
Review image, before over after: `art-source/build/review/a3e-sheep.png`.

- **Graze right:** the wool (bare skin on the shorn sheep) slopes from the shoulder down into the
  back of the head with no dark line between them. The head is redrawn tilted, nose down, with the
  ear at its top back and the near front leg clear behind the jaw. Frame 1 dips the head 1 px.
- **Graze down:** the dark arc over the head is gone. A lit neck with shaded sides runs into the
  crown; the head hangs in front of the chest with the muzzle near the grass and hides the far legs.
- **Front and back walks:** the far legs run from the belly to the hoof, darker than the near legs
  and just inside them, their hooves 1 row higher. Frames 1 and 3 lift diagonal pairs and all legs
  follow the body bob. The lamb had no far legs in these views; it has them now.
- **Side walk:** near legs 2 px inside their edge on the sheep and shorn sheep (the lamb stays at
  1 px). Both stride frames are redrawn with diagonal pairs and no crossing legs.
- **Marks (sheep and lamb):** a few curl clumps one ramp step stronger and a lumpy lower right
  shade; the rest of the coat is left as it was.
- **Sleep breath (all three):** the whole back rises 1 px and its marks move with it.
- **Weak spots left:** the woolly sheep's grazing neck is thick, so the shoulder still reads
  heavy; in graze down the jaw edge touches the near legs' edge and reads as one dark patch; the
  lamb's legs sit close together in the stride; the lifted far hooves are small dark blocks at 1x.
- `px lint`: no palette faults; outline pixels not on step 0 or 1 (on transparency plus against
  another material): sheep 38 + 42, shorn 8 + 58, lamb 12 + 42, fixed parts at the edge.

## Built: A3e-2 pig fixes after the owner's look (2026-12-20)

Two owner points ("pigs eating look like their heads fell off"; "pig walking away looks like ears are
floating above body") and the weak spots above, fixed on `pig.png` and `pig-young.png`. Review image,
before over after: `art-source/build/review/a3e-pig.png`.

- **Graze right:** back, neck and head are one sloping mass with no line between. The head tilts
  nose down, the ear stands at the poll and flops forward, the eye is clear below it and the snout
  disc slants to the grass. The front legs stand 3 px (piglet 2 px) further back, so the near one
  shows behind the jaw. Frame 1 dips ear, head and snout 1 px.
- **Graze down:** a lit neck with shaded sides runs into the crown; the ears hang at the sides and
  the snout is at hoof height, in front of the chest and the far legs.
- **Back walk:** the back of the head shows above the rump with the ears growing out of its sides,
  joined to the back by a soft shade row, in all four frames. The tail is a small curl on the rump.
- **Piglet snout (front and graze down):** a pink disc with two nostrils and a `wool` 1 lower edge.
- **Legs:** front and back walks have a darker far pair inside the near pair, hooves 1 row higher,
  stepping as diagonal partners. Side strides are redrawn with diagonal pairs and no crossing legs.
- **Sleep breath:** the whole back and its marks rise 1 px. Every cell is one connected shape (the
  tail curls were joined only at a corner).
- **Weak spots left:** from behind, the head sits low and wide and can read as a cap at 1x; the
  piglet's far legs are 1 px stubs whose hooves run into the near ones in the step frames; the side
  walk and sleep keep the dark neck line; the piglet's snout disc is soft against its coat.
- `px lint`: no palette faults; outline pixels not on step 0 or 1 (on transparency plus against
  another material): pig 9 + 80, piglet 11 + 90, fixed parts at the edge.

## Built: A3e-3 cow fixes after the owner's look (2026-12-20)

The owner's udder point (ruling 8) and the weak spots above, fixed on `cow.png` and
`cow-young.png`. Review image, before over after in white and after in brown:
`art-source/build/review/a3e-cow.png`.

- **Udder:** one size in every pose. Side walk and graze right: a pink bag 6 px wide and 4 px deep
  inside its outline, joined to the belly in front of the hind legs, lit top left, shaded below, two
  teats; the far hind leg is thinned behind it. Back walk: a bag 8 px wide under the tail tuft,
  which moves with the bob. Sleep: a pink edge by the haunch. None in the front views, where it
  would hang under the muzzle.
- **Cow face:** the dark side lines are gone. The brow is wider than the jaw, the cheeks round in
  and the body's shade sets the head off. In graze down a lit neck runs into the crown and the
  horns stand out at the sides above the ears.
- **Back view:** the poll, horns and ears are one shape joined to the rump by a soft shade row; the
  tail is lit with soft edges. The calf's head is redrawn the same way, its ears drooping a little.
- **Marks:** thigh and shoulder lines, belly and lower right shade one ramp step darker.
- **Legs:** front and back walks have two darker far legs, hooves 1 row higher, stepping as diagonal
  partners of the near pair. The side strides are redrawn with diagonal pairs and no crossing legs.
- **Calf muzzle:** soft pink with two nostrils and a `wool` 1 lower edge.
- **Sleep breath:** the back and its marks rise 1 px together. Every cell is one connected shape.
- **Preview:** `preview.py` gives every coat its own row in both GIFs, for both batches.
- **Weak spots left:** the white cow's horns are pale against its coat from the front; the cow's
  graze down is a wide, plain forehead; the standing cow's far hind leg is a thin strip behind the
  udder; the calf's far legs stand tight against its near legs.
- `px lint`: no palette faults; outline pixels not on step 0 or 1 (on transparency plus against
  another material): cow 21 + 165, calf 3 + 136, fixed parts and marks at the edge.

## Built: A3e-4 goat fixes after the owner's look (2026-12-20)

The owner's udder point (ruling 8) and the faults found on the other barn animals, fixed on
`goat.png` and `goat-young.png`. Review image, before over after:
`art-source/build/review/a3e-goat.png`.

- **Udder (adult only):** one size in every pose, in the cow's pinks. Walk right and graze right: a
  bag 5 px wide and 4 px deep in front of the hind legs, narrowing to two teats, lit top left,
  shaded below, the far hind leg thinned behind it. Back walk: a bag 6 px wide between the hind legs
  with two teats, moving with the bob. Sleep: a pink edge by the haunch.
- **Graze down:** the goat's horns sweep out and back from the crown, the ears stand out below them,
  two eyes sit between, and a lit neck runs into the crown. The kid's head joins the same way, with
  soft nubs for buds.
- **Back views:** the ring is gone. Poll, horns and ears are one shape above the rump, over a soft
  shade row, with a short upright tail. The kid's horn buds are joined to the head, front and back.
- **Front views:** the dark lines down the face are gone; the body's shade sets the face off.
- **Legs:** front, back and graze down views have two darker far legs. In the walks the hooves step
  as diagonal partners. The side strides are redrawn with diagonal pairs and no crossing legs.
- **Marks:** thigh and shoulder lines, belly and lower right shade one ramp step darker.
- **Sleep breath:** back, haunch marks and tail rise 1 px together; the tails are joined to the
  rump. Every cell is one connected shape.
- **Weak spots left:** the kid's buds in graze down are faint (dark ones read as a second pair of
  eyes); the graze down horns are wider than in the front walk; the back tails are soft and quiet
  at 1x; the adult's back view is 2 px wider at the legs than its front view, to fit the udder.
- `px lint`: no palette faults; outline pixels not on step 0 or 1 (on transparency plus against
  another material): goat 38 + 108, kid 24 + 19, fixed parts and marks at the edge.

## Built: A3e-5 pig eating heads, and the cows approved (2026-12-20)

- **Cow and calf approved** by the owner, 2026-12-20 (A3e-3), both coats.
- **Pig and piglet eating poses redrawn** after the owner's second look ("the snout is too big",
  then "the whole head looks wrong"). This replaces the graze poses of A3e-2. From the side the
  back slopes down into a separate lowered head with its own ear, brow, eye and jaw, and a small
  upright snout disc at the grass. From the front the walk's face sits low with the ears at its
  top corners, and the back shows as a hump behind it. Frame 1 dips the head 1 px.
- Review image: `art-source/build/review/a3e-pig-eating.png` (before over after).
- **Sheep, shorn sheep, lamb (A3e-1), goat and kid (A3e-4) approved** by the owner, 2026-12-20, as
  drawn.

## Built: A3e-6 pig eating poses from the walk views (2026-12-20)

Replaces the graze poses of A3e-2 and A3e-5, which the owner said still did not look like the same
pig. Both sheets, row 3 only. Each eating cell now starts from the matching walk cell.

- **From the front:** the walk's own face (ears, eyes, cheek lines, snout) moves down 7 px between
  the front legs, which stand 1 px wider. The back shows above it as a low rounded hump, a step
  darker toward the head, with only a soft line at the crown.
- **From the side:** the walk's own head, ear, eye, cheek line and snout move down, 6 px at the ear
  and 8 px at the snout (piglet 5 and 7), which gives a slight nose down tilt. The back slopes into
  a short neck and the top of the cheek line is left out there. The front legs stand 3 px (piglet
  1 px) further back, so they show behind the jaw.
- Frame 1 is the same head 1 px lower. The neck follows; body and legs stay still.
- Review image: `art-source/build/review/a3e-pig-eating.png` (walk cell beside its eating cells).
  Waiting on the owner's look.

## Owner's look: barn batch approved (2026-12-20)

Pig and piglet approved with the A3e-6 eating poses. With the cows, sheep and goats approved the
same day, the whole barn batch (A3) is done. Next: A1 rules, then A4 hook-up and A5.

## Built: A1 gate rules (2026-12-20)

- `AnimalsState.gates` (`coop`, `barn`; true is open), saved, optional on load, shut for a new building.
  A save without gates opens a building's gate if any of its animals was `outside`. `buildingOpen` is the gate.
- `passAnimalTime(g, from, to)` in `src/core/animals.ts`: one step per 10 minute mark, per open building at most
  `ceil(animals / 6)` animals move, in list order. Before `ANIMALS_HOME_MINUTE` (18:00) on a fair day the animals
  not yet out today walk out; from 18:00 or in wet weather those out walk in; a shut gate moves no one. It keeps no
  state beyond the animals' own flags. `grazed` still means "was out today".
- Callers: the host and single player clock tick in `FarmScene` (with a mark so minutes spent on actions are
  caught up), `leaveFestival`, the sim's `Walker.spend`, and `sleep()` before the clock or weather change
  (the rest of the day to `DAY_END`, so the room's night, which calls `sleep()`, is covered).
- Using the gate: Action on the building's bottom row, coop offset 3, barn offsets 2, 3, 4 (`GATE_TILES`), in
  `resolveAction`; the line says how the gate stands and, when shut, who is still outside. Cues `door.open` and
  `door.close`. A guest sends `animal-gate` (x, y), a farm-only mapped intent with the same reach gate as `pond-use`;
  the guest's own screen shows the line from the predicted state.
- Gone: the Let out and Bring in buttons and the `animal-out` and `animal-in` intents. `letOut` and `bringIn` are
  internal helpers.
- Coats: `Animal.coat`, an index into `animal-coats.json`; names in `src/content/animal-coat-names.json` (chicken
  and cow). A missing or bad coat on load is `id % count`. Hatching rolls one. `keeper-buy` carries `coat`; the
  host refuses a bad one and rolls an absent one.
- Buying: Buy rolls the coat and shows the animal ("Young brown chicken", its price and a name) with Buy it, Name
  and Back; nothing is paid before Buy it, and going back rolls anew. It is an in-game row because the desktop
  wrapper has no `window.prompt` (Name does nothing there yet).
- Judgement calls: the guest's Action line is predicted, not sent back (an intent answer is only a refusal
  reason); the clock tick catches up from the last mark, so a gate opened mid-hour does not lose steps to tool
  minutes; a festival keeps the animals still while time stands still, and they catch up on leaving.

## Built: A4a sheets in game (2026-12-20)

- **Export:** `animals()` in `scripts/art/export_glimpse.py` writes `art/animals/<sheet>/animal-<sheet>.png`
  and `.json` for the 15 sources, once, base palette, failing loudly on a wrong size (64 by 80 or 128 by
  160). Keys `animal-<sheet>-<pose>`, poses in sheet order: `down-0..3`, `right-0..3`, `up-0..3`,
  `graze-down-0/1`, `graze-right-0/1`, `sleep-0/1`, `spare-0/1`. The json carries the `wool` ramp tones.
- **Painter:** `src/scenes/art-animal.ts`. `animalTexture(scene, animal)` returns the key of a cached
  canvas `animal-<sheet>-<coat>` (painted on demand, coat on the `wool` ramp, a bad coat wraps) with the
  frame names above minus the `animal-<sheet>-` prefix. `animalSheetTexture(scene, sheet, coat)` and
  `animalCell(sheet)` (16 or 32) are there for the wandering package. Left is `setFlipX`.
- **Sheet choice:** `animalSheet(animal)` in `src/core/animals.ts` (tested in `tests/animalsheet.test.ts`):
  `<species>-young` below `GROW_DAYS`, `sheep-shorn` for a grown sheep with `shorn`, else the species.
  I added one optional saved field, `Animal.shorn` (set when a sheep's wool is taken in `collect`,
  cleared when it makes wool again, absent on old saves), because `lay` restarts at 0 after wool is
  taken and is also 0 for a sheep that never grew wool, so the two cannot be told apart from the old fields.
- **Indoors:** `drawCoopInside` shows `down-0` (or a flipped `right-0` on odd columns) by day and `sleep-0`
  at night (`petNight`, now exported from `farm-pet.ts`), at the slot, ground shadow sized to the cell.
  Animals with `outside` are no longer drawn indoors (they were before). Sprite depth is `sortDepth`.
  The room redraws on state change, so a night that begins while standing in the room shows at the next
  redraw (A4b's per-frame wandering will own this).
- **Removed:** the placeholder farm animal grids and `animalKey`; `art-animals.ts` keeps only the horse `steed`.
- **Look:** `scripts/playtest/animals-look.mjs <dir>` fills the coop and barn through the state and saves
  day and night shots; the review image is `art-source/build/review/a4a-ingame.png` (git-ignored).
- **Leftover (closed in A4d):** `animalSlots` still lists out animals, which let an out animal be petted
  at its empty slot from the bench; A4d refuses that (the animal is petted where it stands).

## Built: A4b wandering (2026-12-20)

- **Files:** `src/core/animal-wander.ts` (pure choices with an injected random: speed, walk frame pace, reach,
  rest or graze, target picking, spreading a herd over reachable ground; `tests/animalwander.test.ts`) and
  `src/scenes/farm-animals.ts` (one actor per animal in sight, `farm.animalHerd`, synced beside `syncPet`).
  `drawCoopInside` now draws only the furniture.
- **Never saved:** the actors keep their own clock (`herd.t`, advanced by `dt`), tile routes, rests and fades. The
  rules state is only read.
- **Outside:** an animal with `outside` turns up at its building's gate (the middle gate tile) and fades in
  walking out; on entering the map or loading, out animals are spread over open ground within 9 tiles of the gate
  (a flood fill, one to a tile). It walks to a tile 3 to 11 tiles off (young 2 to 6), rests or grazes 2 to 10 s,
  repeats. Blocked means `tileBlocked`, any crop, an exit, the player's tile and other animals. The next tile is
  checked at every tile centre; a change re-plans after a short pause. An animal standing where a crop is planted
  steps off at once. When `outside` turns false it walks home (1.5 times faster when over 12 tiles away) and fades
  at the gate; with no route it fades after 5 s or when off screen. Out at night (shut gate) it stops at the next
  tile and sleeps.
- **Inside:** animals wander the floor by day (never the walls, services, door tile, other animals' slots as
  targets) and at night walk to their own slot and sleep, also when night falls with the player in the room. An
  animal that goes out walks to the door and fades; one that comes in fades in at the door. The product mark
  follows the animal.
- **Barn size:** a 32 cell animal needs both side tiles free of walls (and of other animals when choosing a
  target), except on its slot. This keeps bodies off walls in the rooms; outside the same rule picks resting
  spots, paths may still pass close to a fence.
- **Cost:** at most one search a frame across the herd (wander limit 300, home 2500 expanded tiles), and a
  per-frame memo of tile checks.
- **Frozen herd, fixed:** an animal on a newly sown crop tile found no normal route, asked again every frame and
  used up the one search a frame, so the rest of the herd stood still. Now it takes the shortest way back to open
  ground (`wayOff`; it may cross crops, never anything solid), waits 2 s when there is none, and whoever searched
  goes to the back of the queue. A failed search for a wandering spot tries again after 0.5 to 1.5 s.
  Outside, a barn animal's route may cross any open tile; only the spots it stops at need both sides clear (it
  was stuck for good in the two tile lane between the coop and the barn).
  `scripts/playtest/animals-look.mjs` reports the longest any animal stood still (`longestStillS`).
- **For A4c and A4d:** `animalAtTile(farm, x, y)` gives the animal on a tile, `animalTileOf(farm, id)` its tile,
  `moveAnimalAside(farm, id, fromTile)` steps it one tile away (false means nowhere to go or mid-step, so the
  player passes). `farm.animalHerd.actors` holds position and mode.
- **Leftovers:** a guest ran its own wandering until A4e (built, see "Built: A4e"). The `animalSlots` blocking in `core/blocking.ts` is gone
  (A4c); nothing else relied on it (furniture is not placed in the coop or barn).

## Built: A4c animals and the pet block the player (2026-12-20)

- **Files:** `src/core/creature-block.ts` (pure push rule, `tests/creature-block.test.ts`),
  `src/scenes/farm-creatures.ts` (the one call `walkAmongCreatures` that `FarmScene` makes in place of its
  `move` loop, plus `creatureTileTest` for tap routes and `creatureWaiting`), `moveAnimalAside` and
  `animalTiles` in `farm-animals.ts`, `movePetAside` and `petTiles` in `farm-pet.ts`.
- **Solid where it stands:** an animal holds its current tile and, while walking between tile centres, the
  next one; the pet likewise. Creatures are never added to `farm.tileBlocked` (the animals call it). A tile the
  player's feet box already overlaps at the start of the frame never blocks.
- **Push rule:** the move that a creature tile refuses names the creature in the way. Under 0.3 s it blocks;
  at 0.3 s it is asked to step aside (`ok`, `moving`, `stuck`). `stuck` passes the player at once; `moving`
  (walking, going home, fading in) is waited for; in all at most 1 s, then the player passes that creature until
  the body has entered and left its tiles (or 1.5 s without entering). A fading-out animal does not block.
  The 1 s counts across creatures (fixed 2026-12-20e): two neighbours in the way in turn used to start the wait
  again each time, and held the player up to about 2 s. It starts over only once the player gets on.
- **Stepping aside:** one tile to a side of the push, straight ahead only when both sides are taken (`asideTiles`). A resting animal rests again; an
  outdoor sleeper sleeps again; an indoor night sleeper waits 4 s at the new spot, then walks back to its slot
  (never onto the player's tile). The pet does the same, also sitting or sleeping in the house (it stays at the
  new spot).
- **Pet and the player's tile:** the pet turns back to its tile centre if its next tile becomes the player's.
- **Tap routes:** `planAt` first plans round creature tiles and falls back to the plain route; the push rule runs
  for tap walking too, and the tap walker's 0.6 s give up timer does not run while a push waits.
- **Look script:** `scripts/playtest/animals-block.mjs`.

## Built: A4d petting where it stands (2026-12-20)

- **Action and tap:** `animalAction(farm, front)` in `src/scenes/farm-animals.ts`, called in `FarmScene.action()`
  right after `petAction` and before services. An animal counts when it, or the tile it is stepping to, is the
  faced tile; with the player within a tile, an animal beside the faced tile also counts, but only when that
  faced tile holds no service and no ripe crop (so an animal never steals a shop counter or a harvest). A tap
  on an animal's tile is a hand target in `tapHand` (never till, chop or place). It walks beside the animal and,
  on arrival, pets it only if it is now within a tile of the player (it moved on: nothing happens, no tool swing).
- **Effect:** `pet(g, id)`, once a day each. First time: the heart over the animal, `animal.pet` then the
  species cue 180 ms later, and one line in `farm.message` with its name. Again: a short other line, no heart.
  No speech box (it pauses the farm and there can be 24 animals).
- **The animal:** a wandering animal stops where it is and stands 3 s facing the player; mid-step it finishes
  the step first (`hold`). A sleeper is petted and keeps sleeping. One heading home does not stop.
- **A tapped animal waits:** it finishes its step and stands still until the player can be there (2 s and 0.3 s a
  tile), so a tap does not chase it. One on its way home or asleep is not changed.
- **A tap on its body counts:** a finger anywhere on the drawn animal means that animal (`animalIdAtPoint`), not only
  the tile at its feet; before this a near miss tilled the ground beside it. A villager, the pet, a ripe crop, forage or a service on
  the tapped tile still wins.
- **Bench:** `animal-pet` is refused with "It is outside." for an animal that is out, and `CoopScene` shows no
  Pet button for it (Take and Name stay).
- **Guest:** intent `animal-stroke` (`id`, `map`). The host takes an out animal on a farm map and a home animal
  on its own building's floor, and the sender must stand on that map (`strokeGate`). The host could not check
  distance until A4e; it now does (see "Built: A4e").
- **Look script:** `scripts/playtest/animals-block.mjs` cases i, j, k (Action on an out cow, finger taps on 8
  animals on the farm, a tap in the barn by day and on a sleeper at night). Review image `a4d-pet.png`.

## Design: A4e two players see the same animals (2026-12-20)

- **One runner per map:** the host when they stand on the map, else the connected guest there with the lowest
  player number (p2 before p10). Every client works it out from the positions it already has. Only the runner
  wanders the herd; the host alone cannot, because the herd needs the map's scene.
- **Sharing:** the runner sends compact rows (id, x, y, facing, mode, graze) about 5 times a second while anyone
  else is on the map. The Room takes them only from that map's runner, keeps the latest, and sends them to the
  other players on the map. Followers draw them a little in the past and blended, as other players are.
- **Handover:** the next runner starts its herd from the last known rows, so nothing jumps. A player entering a
  map that someone runs waits for the rows instead of spreading its own herd.
- **Pushing and tapping:** a follower asks the runner to move an animal aside or make it wait. The push rule's
  limits stay, so a lost message never traps a player.
- **Everyone counts:** animals keep off every player on the map, not only the runner.
- **Petting:** the host refuses a stroke from a guest far from the animal's latest row (lenient by a few tiles);
  with no rows known it checks only the map, as before.
- **Never saved.** With one player nothing is sent and nothing changes. The pet is not part of this step.

## Built: A4e two players (2026-12-20)

- **Files:** `src/core/herd-sync.ts` (runner choice, `HerdRow`, validation, blend, `HerdBuffer`),
  `src/net/herdlink.ts` (one `HerdLink` per session, the same API on `HostSession` and `GuestSession`: `isRunner`,
  `send`, `sample`, `ask`, `takeAsks`, `drop`), `src/scenes/farm-animals-net.ts` (role, follower placing, handover,
  asks), `Room` (`herdRunner`, `herdRow`, relay), `strokeGate` in `roomworld.ts`. Tests: `tests/herd-sync.test.ts`
  and a case in `tests/session.test.ts`. Look script: `scripts/playtest/animals-two.mjs` (two pages in one browser
  bridged through an injected pipe and a stand-in WebSocket), picture `a4e-two.png`.
- **Messages (PROTOCOL_VERSION 2):** client `herd` (`map`, `rows`, optional `hand`) and `herdask` (`map`, `ask`:
  `aside` with the player's tile, or `wait` with ms, capped at 15 s); server `herd` and `herdask` (with `from`). Not
  intents: they never touch `GameState`. Rows are `[id, x, y, face, mode, graze]` in pixels, 64 at most, about 5 a
  second, only while someone else is on the map.
- **Runner and followers:** as designed. A follower keeps creating and removing actors from the rules state and
  places each from the rows blended 260 ms in the past; `animalTiles` gives its tile and the newest row's tile while
  it walks. `moveAnimalAside` and `settleAnimal` send an ask (at most one per animal and kind per 0.5 s);
  `moveAnimalAside` answers "moving", so the push rule's 1 s limit lets the player through if nothing comes back.
  Animals keep off every player on the map (tiles and feet boxes).
- **Handover:** a player who becomes runner goes on from where its actors are drawn, each walking to the middle of
  its tile (no jump). A player who comes to a map others stand on waits up to 2 s for rows before spreading its own.
- **Judgement call, the `hand` flag:** the old runner stops sending the moment another player outranks it, and a
  runner alone on a map sends nothing, so the returning host would have no rows. The replaced runner therefore sends
  its rows once more with `hand`; the Room takes that from any player standing on the map (not only the runner) and
  relays it. The Room clears a map's rows when nobody stands on it.
- **Stroke distance:** `strokeGate` refuses a stroke more than 5 tiles (80 px) from the animal's latest row; no row
  known, the map check only, as before.
- **`Animal.outside` on a guest:** the guest's farm copy did not follow the host's `passAnimalTime` during the day
  (it only changed at a night or through an applied gate intent). Fixed small: a guest runs `passAnimalTime` over the
  minutes its clock follows (`FarmScene.syncNet`); the step is deterministic, and the next night's `farm` message
  overwrites the copy anyway.
- **Look results:** cases a to e pass (gap 7 px at most, handovers under 2 px a frame, a guest push and a pet).
  The picture's two pages have different zoom (only the host's page set `worldZoom`).
- **Not done:** the pet is not shared (as designed). Two players who enter the same map in the same instant and are
  both lower than the incumbent rely on the 2 s wait.

## Design: A5 farmstead cows (2026-12-20)

Ruling 7, on the A4 herd. Nothing new is drawn and nothing is saved.

- **Two fixed cows**, one white (coat 0) and one brown (coat 1), both grown. They are made up in code with
  negative ids (-101 and -102; the pet is -1), never put in `state.animals`.
- **When they are out** is a pure function of the state: a fair day from spring to fall (the same weather and
  season rule as the farm's animals, `grazeProblem`), the first from 6:10 am and the second from 6:30 am, until
  6 pm and 6:10 pm. Rain that starts mid-day sends them in. So they are never out at night.
- **Where:** the Forest yard (x 95 to 107, y 23 to 28). It is closed on all sides, so collision alone keeps
  them in. They come out of and go into the byre's open left stall (x 95 and 96, y 22), in the middle of the opening.
- **Behaviour:** the A4 wandering as it is: walk, rest, graze, spread over the yard when the player arrives.
- **No touch:** the player cannot enter the yard or stand beside a cow, so there is no petting and no pushing. A
  tap on a cow means the tile under it, as if no cow were there.
- **Two players:** the A4e rows carry them unchanged, as both games make the same ids.

## Built: A5 farmstead cows (2026-12-20)

Ruling 7 on the A4 herd. Nothing is drawn new, saved or sent new.

- **`src/core/yard-cows.ts`** (pure): the map (`forest`), the stall (tiles x 95 and 96, y 22), the yard box (x 95 to 107,
  y 23 to 28), two grown cows (-101 white, -102 brown; never in `state.animals`) and `yardCowsOut(state)`: a fair day
  (`grazeProblem`, now exported, so the farm and the yard share one rule), the first from 6:10 to 18:00, the second
  from 6:30 to 18:10 (start in, end out, on `ANIMALS_HOME_MINUTE`).
- **One seam in `farm-animals.ts`:** `inYard` and `extrasOf` (the cows as extra animals the map knows), `inSight`
  answers with `yardCowsOut`, and `gateOf` has one branch for the yard (barn only; `dx` of half a tile). The home walk,
  `spawnAtDoor`, `isGateTile` and `spawnOutside` use that gate. The cows pass at pixel x = 96 * 16, the middle of the
  two tiles. Walls and fence are collision, so nothing else confines them; no map was changed.
- **Fade point:** the cow fades in and out on the stall tile (feet at row 22), in front of the open stall's straw. Its
  feet are a pixel above the farmstead picture's foot line, so `actorDepth` lifts a yard cow over the picture there
  (before that it vanished behind the building). The farm's coop and barn sort 4 px further back and need nothing.
- **At every gate (coop, barn and yard):** an animal fading out keeps its back to the player, and one that has just
  come out walks on at once (`atGateMouth`), so the next one does not appear on top of it.
- **Look approved by the owner** (2026-12-20), walk in and walk out included.
- **No touch:** `animalTiles`, `animalIdAtPoint` and `animalAtTile` skip yard cows (`isYardCow`), so taps, petting, the
  push rule and Action never see them. They still keep off each other through `occupied`.
- **Cost:** on the forest map with no cow out and no actor, the herd returns before any per frame work.
- **Two players:** rows accept negative ids and any map (`validRows`, the room and `herdlink` do not look at ids), so
  A4e carries the cows as it is; one assertion added to `herd-sync.test.ts`. The two page script was not run.
- Tests `tests/yard-cows.test.ts` (times, weather, winter, ids, coats, the yard open, reachable and shut).
  Look: `scripts/playtest/yard-cows.mjs <out dir>`.

## Built: naming on the game's own screen (2026-12-21)

Look approved by the owner 2026-12-21.

The desktop wrapper has no `window.prompt`, so naming an animal failed there without a word. Both places (Name in
the coop and barn menu, Name at the keeper's counter) now open the naming screen of the horse (note 59) over the
menu, which is paused behind it.

- The old name is shown selected: typing replaces it, Delete clears it. Enter or Done takes the text; Esc or Cancel
  leaves the name as it was, as does an empty name. The limit is 16 letters and `cleanName` trims as before.
- As for the horse, it types letters, digits and the horse's punctuation, and capitalises each word.
- Intents are unchanged, so a guest's buy and rename still carry the name.

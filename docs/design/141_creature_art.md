# 141: Creature art

Status: settled 2026-12-20f (owner). Build follows the owner's Stardew screenshots.

The mine and woods creatures get their final art (note 115 item 6). Today the sheet
`art/creatures/creatures.png` holds 16 still 16 by 16 placeholders; the three rare creatures
have none and show the generic blob with a gold tint. Motion is code only: the wind up swells
and blinks orange, a hit flashes white (`src/scenes/farm-combat.ts`, `drawCreature`). Rules and
behaviour stay as built (note 22); this note is the look only.

## Rulings (owner, 2026-12-20f)

1. **Look per band (Stardew, from memory, SC-257).** Each band's creatures are drawn in its
   rock colours, so they belong to the floor: the Upper Galleries brown, stone and moss, the
   Cold Deeps blue, frost and pale ice, the Ember Deeps red, char and glow. The three Gloops
   keep their green, blue and red. The burrmouse (secret woods) takes woodland browns. Drawn
   in the version 10 palette, top left light, dark outline per part (note 115 drawing rules).
2. **Own heights (Stardew, from memory, SC-257).** The Old Digger (an old miner skeleton) is
   person height in a 16 by 32 cell, like the machines. Every other creature stays 16 by 16.
   The health bar and the hit box follow the drawn height.
3. **Four directions for the walkers (Stardew, from memory, SC-257).** A creature that walks
   on legs turns four ways: down, up and right drawn, left mirrored from right. Four frames a
   facing. Creatures that do not walk (the Gloops hop and squash, moths and the bat flap) do
   not turn: one loop of four frames, mirrored to face the player's side. The wind up swell,
   the orange blink and the white hit flash stay in code. The sleeping rock crab gets one
   extra frame, tucked in like a rock, in place of today's fade.
4. **Rares are own recolours.** Golden Gloop (from the Gloop), Glimmer Nibbler (from the
   Frostnibbler) and Ember Lantern (from the Lanternmoth) are hand recoloured copies of their
   base frames with gold or glow details and a sparkle. The code gold tint goes.
5. **Moss ramp (owner, 2026-12-20).** A muted olive moss ramp is added to the palette; the Mossbeetle shell uses it.

## The set

| Band | Turns four ways (12 drawn frames) | Loop, no turn (4 frames) |
| --- | --- | --- |
| Upper Galleries | Pebbleback, Rock Crab (+ sleep frame), Mossbeetle | Dustmoth, Gloop |
| Cold Deeps | Frostnibbler, Icicle Hopper, Nabbler | Cave Bat, Blue Gloop |
| Ember Deeps | Cinder Pup, Old Digger (16x32) | Lanternmoth, Ember Gloop |
| Secret woods | Burrmouse | |
| Rares (recolours) | Glimmer Nibbler | Golden Gloop, Ember Lantern |

About 150 frames. The generic blob stays as the fallback for a kind with no picture.

## Steps

- **C0 references.** The owner's Stardew screenshots of the mine monsters, a few per depth,
  each from more than one side where it walks (art references first). List below.
- **C1 to C4, one band a package** (Upper Galleries, Cold Deeps, Ember Deeps, then the
  burrmouse and the three rares): shape pass, an independent reviewer, fixes, hand placed
  marks round, review images with the ground shadow and a human beside them for size, walk
  GIFs. Each band is checked against the approved mine floor art for that band.
- **C5 hook-up.** Sheet with frames per creature, facing from the move, the loop from the
  creature's speed, the Old Digger's tall cell, the rare tint and the sleep fade removed.
  Playtest a floor in each band.

## Screenshots wanted (C0)

In the Stardew mines, a few per depth, 3x zoom, the creature walking if it walks:

- Floors 1 to 39: green slime, bug or grub, rock crab, bat, cave fly.
- Floors 40 to 79: frost jelly, frost bat, dust sprite, skeleton (several sides).
- Floors 80 to 119: red sludge, lava bat, lava crab, metal head.

Saved in the git-ignored `docs/reference/stardew/screenshots/creatures/`. Study only: shapes,
size against the farmer, frame count; never sample pixels (ADR 0002).

## Built: C1a Upper Galleries seed (2026-12-20)

Files in `art-source/creatures/`: `creature-seed.py` (`FROZEN = False`, refuses to run when True),
`review.py`, and the sheets `pebbleback.png`, `rock-crab.png`, `mossbeetle.png`, `dustmoth.png`,
`gloop.png` (indexed, version 10 palette, index 0 transparent, 16 by 16 cells). Review image
`art-source/build/review/c1-upper-seed.png` and walk GIFs `c1-<name>.gif` (git-ignored).

Layout: walkers are 4 columns by 3 rows (down, up, right; left is mirrored in code), frames 0 and
2 stand, 1 and 3 lift one set of legs by a pixel. The rock crab has a 4th row whose first cell is
the sleep frame. Loopers are 4 by 1, facing right: the Dustmoth's four wing positions, the Gloop's
rest, stretch, air and landing squash. Feet and bases touch row 15 (the Gloop hops 3 px up in the
air frame).

Judgement calls:

- Pebbleback is a grub with a back of stone pebbles and a timber face; Rock Crab a stone shell
  over a soil brown body with two claws; Mossbeetle a round dark moss shell with a stone patch or
  two and a timber head; Dustmoth cream and stone grey; Gloop bright green, lighter than the
  moss so it is not mistaken for the beetle.
- No rolled frame for the Mossbeetle (not asked); its round shell already reads as curled.
- The review floor is stone 1 with sparse noise; shades that match it rely on the dark outline.

Weak spots for the shape pass:

- Dustmoth: wings are plain triangles, the silhouette is thin and the body is small; needs body
  mass, a fuzzy fringe and clearer flap frames.
- Rock Crab: claws are small and the up view is a plain slab; the stone body shade matches the
  floor; sleep frame is chunkier than `rock-stone.png`.
- Mossbeetle: very saturated and large next to the others; the right view head is a few pixels;
  add legs with joints and a shell seam in the side view.
- Pebbleback: the front face reads as a mask; the pebble back needs fewer, rounder stones.
- Legs are 1 px lines in all three walkers, with a 1 px lift as the only gait.

## Built: C1b Upper Galleries shape pass (2026-12-20)

The five sheets were redrawn by hand with `px` (grids typed per cell, body, legs and parts as
separate pieces, judged at 8x) and are now the source; `creature-seed.py` is `FROZEN = True`.
`review.py` writes `art-source/build/review/c1-upper-shape.png` and labels the columns of its
size row and its comparison row; the walk GIFs `c1-<name>.gif` are rewritten. Layout unchanged.

- **Gaits (all walkers):** frames 0 and 2 are contact frames with the legs of one side (or one
  diagonal) on the floor and the other side lifted; frames 1 and 3 are passing frames with the body
  up 1 px and the legs drawn in under it.
- **Pebbleback:** a fat segmented timber grub with a soft rounded head in front (two small dark
  eyes, a small mouth) and three round stone pebbles on the back, each with its own outline and top
  left light; four pebbles on the up view and a tapered tail. Short 2 px stub legs. Side view: grub
  length, segment lines, head low at the front.
- **Rock Crab:** low and wide. A stone shell (light top left, crack marks, darker rim underneath)
  over a warm soil body band with two eyes, a darker soil underside, two big claws held in front,
  two bent legs splayed out a side. Up view: a lit back ridge on the shell, legs splayed behind.
  Side view: a long low shell, the claw leading at the front, eye on a stalk, short legs under.
  Sleep frame: a rounded stone close to `rock-stone.png` in size and soft lit outline, one claw tip
  showing at the bottom right.
- **Mossbeetle:** 13 px wide, round, muted moss shell (the `needle` ramp) with a dark split line,
  a lit top left highlight and a dark rim; a small dark head under the rim with mandibles. Short
  bent legs, three a side; the side view head sits inside the cell.
- **Dustmoth:** a fat fuzzy cream body (about 7 by 4 with the head) with an eye and two small
  antennae; broad rounded wool wings with a dark edge and a pale spot, a near and a far wing. The
  four frames are wings up, level, down (body 1 px up), level. It flies: the body sits with its
  bottom on row 11 and the shadow under it.
- **Gloop:** unchanged shape; the lit top left outline is now leaf 1 instead of leaf 0, and the
  air frame is redrawn 12 by 10 so it keeps the volume of the rest frame.

Weak spots for the independent review:

- Mossbeetle colour: the `needle` ramp reads teal rather than a yellow moss green; it is muted and
  told apart from the Gloop, but the palette has no muted yellow green ramp with enough steps.
- Dustmoth: small next to the others and the level wing frames still overlap the body top; the
  wings are plain shapes without vein marks.
- Rock Crab: the down view claws are mittens with a two pixel notch; the legs are 1 px soil lines,
  so at 1x the up view can still look leggy; the side legs are short sticks.
- Pebbleback: the side view head is a square block with an eye; the down view head is boxy.
- Legs in all walkers are typed per side, not drawn as a real stride (no forward and back reach),
  and frames 1 and 3 are the same picture.
- Outlines: `px lint` lists rock crab outline pixels not on step 0 or 1 (the sleep frame's soft lit
  outline and the claw lights), left on purpose.

## Built: C1c Upper Galleries review (2026-12-20)

Independent review of the five C1b sheets, crop by crop at 8x and at 4x beside the person, the
chicken and `rock-stone.png` with the ground shadow, and the walk GIFs frame by frame. Review image
`art-source/build/review/c1-upper-review.png`, GIFs `c1-<name>.gif` (git-ignored). Layout unchanged.

- **Findings, worst first:**
  1. Mossbeetle read teal, not moss: the `needle` ramp is a blue green and broke the band ruling
     (brown, stone and moss).
  2. Dustmoth was small and busy: the wings overlapped the body, the far wing was a dark wool
     blob that read as a hole, and the four frames were noise at 1x.
  3. Pebbleback read boxy: a square head in the down view, a block head in the side view, a
     rectangular body, and small pebbles that were mostly outline (a pile of dark rings in the up
     view).
  4. Rock Crab up view: a stone on four straight 1 px stilt legs.
  5. Walk stride: frames 1 and 3 were the same picture in all three walkers, so the cycle was a
     two frame bob; the crab and beetle passing frames had straight dot legs.
  6. Mossbeetle side view: the head and the front leg touched the right cell edge.
  7. Review image: the "crab asleep" label printed as "crabasleep" (the default font drops the
     space).
- **Fixed with `px` (indices written through `px.write_indexed`):**
  - Mossbeetle recoloured from `needle` to the `grass` ramp, kept dark (shell on steps 1 and 2,
    light on 3, outline 0), so it reads as deep moss and stays well apart from the bright `leaf`
    Gloop. The palette has no muted olive ramp with enough steps (`olive` has one); `grass` is the
    nearest moss green. Side view head and leg moved 1 px in, column 15 empty.
  - Dustmoth redrawn as a front view with the head turned right (eye and antennae on the right):
    a fat cream body 5 px wide with a round head in front of two broad wool wings, 11 to 13 px
    across. Frames: wings up, level, down (body 1 px up), level. The body is always drawn over the
    wings with its own outline.
  - Pebbleback redrawn from round parts: a fat grub body wider in the middle, a round head (down
    view, side view) or a rounded tail (up view), three or four bigger pebbles, short 2 px stub legs.
    Side view: rear segment, middle segment and head as three rounded parts, head inside the cell.
  - Rock Crab up view: the stilts replaced by two bent legs a side (knee out and up, foot splayed
    low), the planted side and the lifted side swapping between the two halves of the cycle.
  - Stride: frame 1 lifts the right (or front) feet and frame 3 the left (or back) ones in every
    walker; the Pebbleback's legs also step forward and back in the side view.
  - `review.py` draws labels word by word, so the label reads "crab asleep".
- **Left for the hand marks round:** eyes and a glint on each (the Pebbleback and crab eyes are
  plain void dots), top left highlights on the pebbles and shells, moss flecks and a stone patch
  on the Mossbeetle shell (the grass green is still a little bright for moss at 4x), wing spots
  and a soft fringe on the Dustmoth, segment marks on the Pebbleback body, claw notches on the
  crab. `px lint` outline counts are informational as before (soft lit outlines, eyes and feet).
  `px check-all` does not cover `art-source/creatures/`; `px lint` on each sheet shows no palette
  fault.

## Built: C1d Upper Galleries hand marks (2026-12-20)

Hand marks on the five sheets, placed with `px` (indices written through `px.write_indexed`),
each mark at the same spot in every frame of a facing and shifted with the body bob (the shift
read from the frame itself, each target pixel checked against its expected old colour). Layout,
silhouettes, outlines and sizes are unchanged. Review: `art-source/build/review/c1-upper-marks.png`
and the `c1-<name>.gif` walk and loop GIFs. `px lint` on each sheet: zero palette faults.

- **Pebbleback:** a second lightest stone pixel (stone 4) on the top left of the two side pebbles
  in every facing (the middle pebble already had its own); two or three short timber 2 lines across
  the body (down view three, up view two, side view two vertical ones). The eyes are single dark
  pixels in all views, so no glint (the 1 px rule).
- **Rock Crab:** a second lightest shell pixel on the top left in every facing, including the
  asleep stone; a 1 px notch of soil 0 at each claw tip, following the claw through its swing (down
  and up views; one notch on the side view claw; none on the asleep stone, where the claws are
  tucked). The eyes are single dark pixels, so no glint.
- **Mossbeetle:** four clumps of two or three needle 3 pixels (a duller, greyer green) on the shell
  and one small stone patch (stone 3 and 2, three px); the lone brightest grass 3 shell pixel
  dropped to grass 2. The grass ramp has no duller step, so the shell body stays on grass 1 and 2
  and the flecks and the stone patch carry the "grown over" look.
- **Dustmoth:** one pale spot per wing (two vertical px of wool 5), a fringe of two px on each
  outer wing edge one or two steps darker (wool 2 left, wool 1 right), and two body dots (cream 1
  and cream 2) at the segments, riding the body bob.
- **Gloop:** its existing shine pixel widened by one (leaf 5, two px). Eyes and the rest untouched.
- **For the owner's look:** the Mossbeetle flecks read teal at 4x (needle 3 is the only duller
  green in the palette); say if you want them in grass or sage instead. The Pebbleback and crab
  eyes stay unglinted until a 2 px eye is wanted (a shape change). The crab claw notches are one
  dark pixel and are the mark most likely to want a second pass.

## Built: C1e moss ramp (2026-12-20)

- **Ramp:** `moss`, letter `j`, appended at indices 247 to 251 (palette now 252 entries),
  built in `make_palette.py` by the same rules: hue bends yellower and saturation falls in the
  light. Hue 64, 62, 60, 57, 54; saturation 62, 56, 50, 44, 38; value 20, 34, 48, 62, 76.
  Colours: `j0` #313313, `j1` #555726, `j2` #7a7a3d, `j3` #9e9b59, `j4` #c2ba78.
  It is warmer and duller than `grass`, and not teal like `needle`.
- **Variants:** core, never in a variant. It is a creature colour, not land, so every
  `elderglen-*.gpl` just carries the five entries unchanged.
- **Mapping (colour only, no pixel moved):** shell `grass` 0, 1, 2 to `moss` 0, 1, 2 (outline
  to the darkest step; top left light kept); the `needle` 3 flecks to `moss` 3, so they read as
  pale moss tufts. The stone patch and legs are untouched. The shell is now clearly apart from
  the bright Gloop green.
- **Review:** `art-source/build/review/c1-upper-olive.png`.

## Approved: C1 Upper Galleries (owner, 2026-12-21)

The owner approved all five Upper Galleries creatures as drawn (Pebbleback, Rock Crab with the sleep
frame, Mossbeetle on the moss ramp, Dustmoth, Gloop), including the 1 px eyes and the one pixel claw
notches. The C1 pattern (seed, shape pass, independent review with fixes, hand marks) carries to C2
to C4.

## Built: C2a Cold Deeps seed (2026-12-21)

Files in `art-source/creatures/`: `creature-seed-c2.py` (`FROZEN = False`, refuses to run when
True), sheets `frostnibbler.png`, `icicle-hopper.png`, `nabbler.png` (walkers, 4 by 3: down, up,
right), `cave-bat.png` and `blue-gloop.png` (loopers, 4 by 1, facing right). `review.py c2` writes
`art-source/build/review/c2-cold-seed.png` and `c2-<name>.gif`; no argument or `c1` is the C1
output as before. The review floor is still stone 1 (not a cold tone). `px lint`: zero palette
faults on all five.

Layout and gait follow the C1 lessons: frames 0 and 2 contact, 1 and 3 passing with the body up 1
px (1 lifts the right or front feet, 3 the left or back ones), 2 px stub legs, parts as separate
outlined pieces, side view inside column 14, feet on row 15, the bat's bottom on row 11. The hopper
frames are crouch, push, air, land in every facing.

Ramps (all core, lower case, so no season change): Frostnibbler `glass` (pale ice) with `limewash`
frost tufts and teeth, outline `azure` 0; Icicle Hopper `azure` with `water` 0 outline and `glass`
icicles; Nabbler `shoal` hood and cloak, `silver` skin, `stone` sack; Cave Bat `water` 0 and 1
body, `void` 0 eye and frost `glass` wing edges; Blue Gloop is `gloop.png` with `leaf` 0 to 5
swapped for `water` 0 to 5, no pixel moved (eyes unchanged).

Judgement calls: the Frostnibbler back is smooth glass with cream tufts, so the rare crystal glints
have room; the bat is a front view with the head turned, like the Dustmoth.

Weak spots for the shape pass:

- Frostnibbler: the down view reads as a cat (ears and a flat face); the side view is a block with
  tufts reading as a crown; legs are pale 2 px stubs with a dark foot only.
- Icicle Hopper: icicles are thin and cut the body in the up view; the air frame's trailing legs
  are single pixels; the face is only an eye bump and a mouth line.
- Nabbler: hands are 2 by 2 blocks beside the cloak, the down and up faces are small, the sack
  in the up view is a plain disc; the grey blue is close to the stone floor, outline carries it.
- Cave Bat: wings are flat polygons with a 2 px frost edge; frames 1 and 3 are the same picture
  (both level); the ears are single pixels.
- Blue Gloop is final (a recolour); it is close to the bat's water body at 1x.

## Built: C2b Cold Deeps shape pass (2026-12-21)

The four Cold Deeps sheets were redrawn by hand with `px` (grids typed per cell, body, head, limbs
and parts as separate pieces, judged at 8x and at 4x beside the person, indices written through
`px.write_indexed`) and are now the source; `creature-seed-c2.py` is `FROZEN = True`. `review.py c2
c2-cold-shape.png` writes `art-source/build/review/c2-cold-shape.png` (a second argument names the
image) and the `c2-<name>.gif` walk GIFs. Layout and file names unchanged; the Blue Gloop untouched.

- **Frostnibbler:** a low, long shrew. Side view: a long body, a round head with a pointed snout,
  a linen nose, buck teeth under it, a small round ear, three frost tufts on the back, a dark tail
  nub, four bent 2 px legs (near legs lit, far legs dark). Down view: round back, small round ears,
  big face with eyes, nose and teeth, front paws only. Up view: round back with three tufts, ears,
  tail. Colour moved down a step: body on `glass` 1 with `glass` 2 and 3 light, `glass` 0 belly.
- **Icicle Hopper:** redrawn as a toad. Eye bumps on top (azure 4 white, void pupil), a mouth line
  and a paler throat in the down and side views. Icicles are 3 to 4 px wide `glass` cones with an
  `azure` 0 outline, drawn behind the body, so the body outline is unbroken. Frames crouch, push
  (legs straight, back legs braced), air (all legs 2 px, hanging or trailing) and land (splayed).
- **Nabbler:** hood moved from grey `shoal` to `water` 3 to 5 (water 1 outline), cloak stays
  `shoal`. Big face (2 px eyes, a toothy grin), pointed `silver` ears out of the hood, pale hands
  with fingers. The `stone` sack is now carried in one hand with its tie showing: right of the body
  in the down view, left in the up view, in front of the body in the side view, the far hand
  reaching forward.
- **Cave Bat:** recoloured away from the Gloop: `root` 1 wings with a `root` 2 lit band along the
  arm and `root` 0 outline, `limewash` 1 to 3 fur. A round body under a round head (eye turned
  right), ears 3 px tall, broad wings with scalloped finger edges. Frames: up, level on the down
  stroke, down (body 1 px up), level on the up stroke (tips raised), all different.
- **Gaits:** frames 0 and 2 contact (legs reaching forward and back), 1 and 3 passing with the body
  up 1 px; 1 lifts the right or front feet, 3 the left or back ones. Side views keep column 15
  empty, feet on row 15, the bat's bottom on row 11 (row 10 in the down frame).

Weak spots for the independent review:

- Frostnibbler up view still reads a little like a pot with handles (ears on a narrow head strip
  over a wide back); its tufts in that view are small diagonal strokes.
- Nabbler side view is busy at 1x (hood, ear, face, hand and sack in 16 px); the hood shares the
  `water` ramp with the Blue Gloop, apart only by shape.
- Icicle Hopper: the small icicle hides behind the right eye in the down crouch; the side thigh
  is a separate block; the air frame back legs are a stepped diagonal.
- Cave Bat: the head and body stack reads lumpy at 8x; the up frame wings are thin arms.
- No hand marks yet (eye glints, fur flecks, frost edges on the wings, sack stitching).
- `px lint` outline counts are informational (lit outlines, feet and part joins).

## Built: C2c Cold Deeps review (2026-12-21)

Independent review of the four C2b sheets, crop by crop at 8x, at 4x beside the person, the chicken
and `rock-stone.png` with the ground shadow, and the walk GIFs frame by frame. Review image
`art-source/build/review/c2-cold-review.png`, GIFs `c2-<name>.gif` (git-ignored). Layout, file names
and the Blue Gloop unchanged; the seed stays frozen.

- **Findings, worst first:**
  1. Cave Bat was purple (`root` ramp), which broke ruling 1 (blue, frost and pale ice). Its head
     read as a square skull with one big eye, and the head and body stacked as two lumps.
  2. Icicle Hopper down and up views were flat trapezoid blocks; in the push and air frames the
     legs were straight stilts under a box.
  3. Frostnibbler down and up views were small and read as a pot with handles (up) or a round face
     with ear bars (down). A first redraw with corner ears read as a cat, so the ears went.
  4. Nabbler side view is busy at 1x (hood, ear, face, hand and sack), but it reads; no clear win
     from simplifying, so it is unchanged.
  5. Stride: checked in code on all three walkers. Frames 0 and 2 differ, 1 and 3 differ, 1 and 3
     ride 1 px up, feet on row 15, side views keep column 15 empty, the bat's bottom on row 11 (row
     10 in the down frame). No fault found.
- **Fixed with `px` (indices written through `px.write_indexed`):**
  - Cave Bat redrawn in night blue: `azure` 1 body with `azure` 2 light, `water` 1 wing membrane,
    `water` 0 outline, a `glass` 1 frost arm along each wing's leading edge, two small `glass` 3
    eyes turned right. Head and body are one rounded mass with two pointed ears; wings are broad
    with a scalloped trailing edge, readable at 1x. Frames: up, level, down (body 1 px up), level
    with the tips raised. Much darker than the Blue Gloop and a different shape.
  - Icicle Hopper down and up views rebuilt from parts: a round squat body (domed top between the
    eye bumps, a small pale throat, the back view darker toward the bottom right), round haunches
    out at both sides, bent and splayed legs (push: knee out, foot planted; air: hanging bent; land:
    feet flat and splayed), icicles behind the head (down) or growing from the back (up). The side
    view is untouched.
  - Frostnibbler down and up views drawn from a rounded mask (domed top, wide low belly, outline on
    the edge, lit top left): wider than tall, splayed paws, a forward and a back paw that swap
    between frames 0 and 2. Down view: eyes, linen nose and teeth, three frost tufts behind the head.
    Up view: three tufts along a darker `glass` 1 spine strip, one above the outline, and the tail
    nub under the rump. The side view is untouched.
- **Left for the hand marks round:** eye glints on the hopper and the nibbler (2 px eyes); a fang
  or two and a nose on the bat, and finger lines in the wing membrane; frost flecks on the hopper
  back and on the nibbler fur; a pale rim on the hopper icicles where they meet the body; sack
  stitching and a hood shine on the Nabbler; claw tips on the nibbler paws. `px lint`: zero palette
  faults on all four sheets; outline counts are informational as before (lit parts, feet, joins).

## Built: C2d Cold Deeps hand marks (2026-12-21)

Hand marks on the four sheets, placed with `px` (indices written through `px.write_indexed`), each
mark at the same spot in every frame of a facing and shifted with the body bob (the shift read from
the frame itself, each target pixel checked against its expected old colour before writing).
Layout, silhouettes, outlines, sizes and gaits are unchanged; the Blue Gloop and the frozen seed are
untouched. Review: `art-source/build/review/c2-cold-marks.png` and the `c2-<name>.gif` GIFs. `px
lint` on each sheet: zero palette faults. No new palette step: every mark uses an existing step.

- **Icicle Hopper:** an eye glint (`glass` 3 on the top left pixel of each `azure` 4 eye white, in
  the down and side views, every frame); the base of every icicle lifted to `glass` 3 where it meets
  the body, a pale rim (down, up and side views); frost flecks on the back, `glass` 3 on the `azure`
  body (up view three, side view two or three following the crouch and air frames).
- **Frostnibbler:** the eyes are single `void` pixels in every view, so no glint (the 1 px rule).
  Three frost flecks (`limewash` 4) in the fur in each facing; claw tips, a `limewash` 4 pixel on
  the outer lower corner of each paw (down view two, side view two or three following the gait).
- **Nabbler:** the tie is a three pixel `timber` 2 and 3 band across the sack neck; the stitching is
  a two pixel `stone` 1 seam down the sack; a two pixel `water` 6 shine on the top left of the hood
  (down, up and side views).
- **Cave Bat:** a nose dot (`water` 0) between the eyes, two pale fangs (`glass` 3, 1 px each) under
  the face, riding the down stroke; one two pixel finger line (`water` 0) in each wing, following the
  wing through the flap (diagonal in the up frame, vertical in the others).
- **For the owner's look:** the Frostnibbler flecks and claw tips are warm `limewash` against the
  cool fur and read cream; say if you want them `glass` 3 instead. The Hopper icicle rims are the
  smallest mark (one to three pixels). The bat finger lines are the same colour as the wing outline,
  so they read as extra outline in the level frames. The Nabbler tie band reads brown on the cool
  sack, as intended, and may want a cooler step.

## Approved: C2 Cold Deeps (owner, 2026-12-21)

The owner approved all five Cold Deeps creatures as drawn (Frostnibbler, Icicle Hopper, Nabbler,
Cave Bat in night blue, Blue Gloop), including the C2d marks as placed (cream flecks and claw tips on
the Frostnibbler, the brown sack tie, the bat finger lines, 1 px eyes without glints).

## Built: C3a Ember Deeps seed (2026-12-21)

Files in `art-source/creatures/`: `creature-seed-c3.py` (`FROZEN = False`, refuses to run when
True), sheets `cinder-pup.png` (16 by 16 cells) and `old-digger.png` (16 by 32 cells, person height,
ruling 2), both walkers 4 by 3 (down, up, right), `lanternmoth.png` and `ember-gloop.png` (loopers, 4
by 1, facing right). `review.py c3` writes `art-source/build/review/c3-ember-seed.png` and
`c3-<name>.gif` (git-ignored): the floor patch is a warm dark red brown, the person stands beside
them with the ground shadow, and a comparison row shows frame 0 of the approved C1 and C2 creatures
next to the four C3 ones. `c1` and `c2` output is byte for byte unchanged. `px lint`: zero palette
faults on all four.

Gait and layout as C1 and C2: frames 0 and 2 contact, 1 and 3 passing with the body up 1 px (1 lifts
the right or front feet, 3 the left or back ones), 2 px stub legs, side views keep column 15 empty,
feet on the bottom row of the cell (row 31 for the Digger), the moth's bottom on row 11. The moth's
frame 3 has its wing tips raised so frames 1 and 3 differ.

Ramps (all core, lower case, so no season change; no purple, blue or green): Cinder Pup `stone` 0 to
2 and `bark` 0 char, `amber` 3, `gold` 3 and `roof` 3 and 4 ember cracks and tufts, `gold` 4 eyes,
`void` 0 outline; Old Digger `cream` 0 to 4 soot warm bones, `void` 0 sockets with an `amber` 3
glow, `amber` 1 and 2 rusty pick head, `bark` 3 handle, `bark` 0 to 2 cap; Lanternmoth `gold` 3 and
4 glow body with `amber` outline, `cloth` 0 to 2 wings with `roof` 4 ember edges; Ember Gloop is
`gloop.png` with `leaf` 0 to 5 swapped for `cloth` 0 to 5, no pixel moved (eyes unchanged).

Judgement calls: `cloth` is the red for the gloop (the clearest red with six steps; `roof` is nearer
orange); the Digger is stooped but its cap top stands about a head above the person's hair at 4x
(size check at review); the pup is a charcoal dog with a lit tail tuft; the moth is a front view with
the head turned right, like the Dustmoth and the bat.

Weak spots for the shape pass:

- Cinder Pup: the down and up views are a boxy bear-like head with ear triangles; cracks are
  scattered single pixels; the side view has a tall single ear and a thin tail tuft; legs are plain
  grey stubs.
- Old Digger: skull and cap are big and round (a mushroom look in the up view, which has no face);
  legs bow out like a hoop; the pelvis and ribs do not join; the arms are single bone lines; in the
  side view the pick is a thin diagonal that reads as a pack strap; the jaw is a few pixels.
- Lanternmoth: the body is a narrow glowing pillar, the head is a small blob; wings are flat
  polygons with a 2 px edge; antennae are single pixels; frame 3 raises the tips only a little.
- Ember Gloop is final (a recolour); it is close to the moth's wing red at 1x.

## Built: C3b Ember Deeps shape pass (2026-12-21)

The three drawn Ember Deeps sheets were redrawn by hand with `px` (grids typed per part: head, body,
legs, tail, pick, wings; composed per frame, judged at 8x and at 4x beside the person, indices
written through `px.write_indexed`) and are now the source; `creature-seed-c3.py` is `FROZEN =
True`. `review.py c3 c3-ember-shape.png` writes `art-source/build/review/c3-ember-shape.png` and the
`c3-<name>.gif` walk GIFs. Layout and file names unchanged; the Ember Gloop untouched (final
recolour).

- **Old Digger:** brought down to just under person height: cap top on row 7, feet on row 31, 25
  rows against the person's 27. Smaller skull (8 wide) under a flat miner's cap with a brim line
  and a lamp spot; 2 by 2 void sockets with an amber glow, a tooth row. A ribcage with a spine
  down the middle, a lumbar spine and a pelvis that join, straight 2 px legs with knee knobs and
  feet. Arms are 2 px bones (lit side and outline) with a hand. The pick is carried the same in
  every facing: held at its head in the left hand like a walking stick, handle to the floor
  (screen right in the down view, screen left in the up view, in front of the body in the side
  view), so it reads as a pickaxe and not a strap. Side view stooped: the skull sits forward of
  the ribs. Up view: the back of the skull, cream, no face.
- **Cinder Pup:** a small charcoal dog, darker than the seed (`stone` 0 body, `stone` 1 and 2 lit
  top left). Down view: pointed ears set wide, eyes high, a lighter muzzle with a black nose and an
  ember mouth, a chest seam. Up view: ears, the back of the head, a tail up over the rump with an
  ember tip, a seam down the left flank. Side view: two ears (far one dark), a 2 px snout with the
  nose at the tip, a curled tail with a glowing tip, four legs (near ones lit, far ones `stone` 0)
  with paws. The ember cracks are now joined seams (`roof` 3 edge, `amber` 3 and `gold` 3 and 4
  core), a Y on the chest and stepped diagonals on the flank, not single pixels.
- **Lanternmoth:** a fat glowing lantern body (`gold` 3 and 4, banded `amber` 3 and `roof` 3, `amber`
  1 outline) under a round char head with the eye turned right, feathered 2 px antennae. Wings are
  dark char red (`bark` 1 and `cloth` 1, `roof` 3 leading edge, void outline), rounded with a
  forewing and a hindwing lobe, so at 1x it reads as a dark moth with a glowing body, well apart
  from the bright red Gloop. Frames: up, level, down (body 1 px up, bottom row 10), level with the
  tips raised high, all four different.
- **Gaits:** frames 0 and 2 contact, 1 and 3 passing with the body up 1 px, 1 lifts the right or
  front feet, 3 the left or back ones. The Digger's planted foot stays on row 31 in the passing
  frames (thigh 1 px longer) and the stick lifts with the step. Side views keep column 15 empty,
  feet on the bottom row.

Judgement calls: the pick is a walking stick (an old stooped miner leaning on it) rather than over
the shoulder, which in 16 px wide cells read as a strap; the pup keeps upright pointed ears (a
jackal like dog) with the muzzle carrying the dog read; the moth wings moved off `cloth` 2 to darker
`bark` 1 and `cloth` 1 to stay apart from the Gloop.

Left for the review and the hand marks:

- Cinder Pup down view may still read a little cat like at 1x (pointed ears, round face); the up
  view is a dark mass with the tail; the side legs are busy at 8x.
- Old Digger ribcage reads as a grid at 8x; the pelvis is small; arms do not swing.
- Lanternmoth wing lower edges are spiky in the level frames; the head is small.
- Hand marks (C3d): eye glints (pup, Digger sockets, moth), the Digger's nose hole and cap lamp
  glint, bone highlights and cracks, rust flecks on the pick head, ember flecks and soot on the pup,
  wing spots and a soft fringe on the moth.
- `px lint`: zero palette faults on all four sheets; outline counts are informational (lit bone
  edges, seams and part joins).

## Built: C3c Ember Deeps review (2026-12-21)

Independent review of the three C3b sheets and the Ember Gloop, crop by crop at 8x, at 4x beside the
person, the chicken and `rock-stone.png` with the ground shadow, beside the approved C1 and C2
creatures (comparison row) and against the Stardew reference row (shape and size only), and the walk
GIFs frame by frame. Review image `art-source/build/review/c3-ember-review.png`, GIFs `c3-<name>.gif`
(git-ignored). Layout and file names unchanged; the seed stays frozen.

- **Findings, worst first:**
  1. Cinder Pup read as a cat in every view: pointed upright ears and a flat face with eyes high
     (down), a dark mass with no parts (up), and in the side view a light grey wedge of a head over
     diagonal legs that tangled at 4x, the body sitting low.
  2. Old Digger down and up views: contact frames 0 and 2 were the same picture (no arm swing, the
     legs identical), which breaks the gait rule. The ribcage read as a grid at 8x (an outline
     column down each side and between the ribs in the side view), and the pelvis was a 5 px bar.
  3. Lanternmoth lower wing edges: in the level frame the hindwing outline stopped short of the body,
     leaving a notch each side; in the down stroke the right wing's lower edge had a gap the left
     did not. The head was 3 px wide on its lower row.
  4. Ember Gloop (final recolour, report only): reads as a Gloop, clearly apart from the moth at 1x;
     no change.
  5. Size: the Digger stands just under the person; the pup and moth sit with the chicken and the
     C1 and C2 creatures. Nothing out of scale against the reference row.
- **Fixed with `px` (indices written through `px.write_indexed`):**
  - Cinder Pup redrawn from parts (each part gets its own `void` outline): drooping ear flaps beside
    the head, a pale `stone` 3 muzzle with a 2 px black nose, glowing `gold` 4 eyes at mid head, a
    `roof` 4 tongue, an ember seam down the chest. Up view: the back of the head lit top left, an
    ember seam along the spine and a 2 px tail standing over the rump with a glowing tip that sways
    between the contact frames. Side view: a dark head with a muzzle and nose at the tip, a floppy
    ear, the tail up with a glowing tip, the body raised on 4 px legs (near legs lit, far legs
    `stone` 0) that spread in contact and stand under the body in passing.
  - Old Digger: ribs drawn as arcs (lit rib rows with ends dropping to the sides, `cream` 1 gaps,
    a sternum or spine line) in the down and up views, and as sloping bands in the side view; the
    pelvis is 7 wide and 2 rows. The free arm swings back in frame 0 (hand out) and forward in frame
    2 (foreshortened), hanging in the passing frames, in the down and up views.
  - Lanternmoth: the hindwing lower edges are closed to the body in the level frames, the down
    stroke's right lower edge mirrors the left, and the head's lower row is 4 px.
  - Gaits checked in code: frames 0 and 2 differ and 1 and 3 differ on every walker view, 1 and 3
    ride 1 px up, feet on the bottom row, side views keep column 15 empty.
- **Judgement calls:** the pup's ears now hang (a dog read at 1x) instead of the upright jackal ears;
  the up view stays mostly charcoal, as a charcoal dog seen from behind is, with the spine seam and
  the tail giving it parts. No far arm was added to the Digger's side view (it would cross the ribs);
  there the stick hand and the legs carry the step.
- **Left for the hand marks round:** eye glints (pup, Digger sockets, moth), a nose shine on the
  pup, ember flecks and soot on the pup's coat, a lighter paw edge on the pup's near legs; the
  Digger's nose hole, cap lamp glint, bone highlights and cracks, rust flecks on the pick head; wing
  spots and a soft fringe on the moth. `px lint`: zero palette faults on all four sheets; outline
  counts are informational as before (lit bone edges, seams and part joins).

## Built: C3d Ember Deeps hand marks (2026-12-21)

Hand marks on the three sheets, placed pixel by pixel through `px.write_indexed`, each mark at the
same spot in every frame of a facing and shifted with the body bob (each target pixel checked
against its expected old colour before writing). Layout, silhouettes, outlines, sizes and gaits are
unchanged; the Ember Gloop is untouched. Review: `art-source/build/review/c3-ember-marks.png` and
the `c3-<name>.gif` GIFs. `px lint` on each sheet: zero palette faults. No new palette step.

- **Cinder Pup:** the eyes are single `gold` 4 pixels, already the brightest step, so no glint (the
  1 px rule). Nose shine: `roof` 5 on the left nose pixel (down view), `stone` 4 on the muzzle tip
  (side view). Ember flecks: two `roof` 3 pixels on the coat in the down view, one in the up view
  (head) plus one beside the hip glow, one in the side view. Soot: `stone` 0 on one or two lit `stone`
  1 pixels (ear, shoulder). Paw edge: the lowest `stone` pixel of each leg lifted one step, in every
  facing and gait frame.
- **Old Digger:** the sockets already carry `amber` 3 glints and the cap lamp is a single `amber` 4
  pixel, so no new glints there. Nose hole: `cream` 0 and void pixels low on the nose bridge (down
  view). Bone highlights: `cream` 4 on the skull top left, the shoulder and the upper arm (down and
  up views), the skull in the side view. Cracks: a two pixel `cream` 1 and 2 crack on the skull
  (down, up, side) and one `cream` 1 pixel on the left thigh (down and up views, columns 0 to 2, and
  the side view, columns 0, 1 and 3). Rust: two `bark` 2 flecks on the pick head, following the head.
- **Lanternmoth:** a second eye (`gold` 3 on the left head pixel, mirroring the `gold` 4 eye), one
  `amber` 3 spot on each wing following the wing through the flap, and a soft fringe: every other
  wing pixel above the lower edge raised to `roof` 3.
- **For the owner's look:** the pup flecks and soot are one pixel and read at 4x, not at 1x. The
  moth fringe is the least visible mark; the second eye is a colour change only, but it is the one
  mark that adds a feature, say if you want it removed. Left thigh cracks skip the frames where
  the leg bones sit differently.

## Approved: C3 Ember Deeps (owner, 2026-12-21)

The owner approved all four Ember Deeps creatures as drawn (Cinder Pup with hanging ears and ember
seams, Old Digger just under person height with the pick carried as a walking stick and soot cream
bones, Lanternmoth with char red wings and a glowing body, Ember Gloop on the `cloth` ramp),
including the C3d marks as placed (the moth's second eye kept).

## Built: C4a burrmouse seed and rares (2026-12-21)

Files in `art-source/creatures/`: `creature-seed-c4.py` (`FROZEN = False`, refuses to run when
True), `burrmouse.png` (16 by 16 cells, 4 by 3: down, up, right, left mirrored in game), and the
three rares `golden-gloop.png`, `glimmer-nibbler.png` (4 by 3) and `ember-lantern.png` (4 by 1).
`review.py c4` writes `art-source/build/review/c4-woods-rares-seed.png` and `c4-<name>.gif`
(git-ignored): sheets at 8x, each creature at 4x on its band floor (woods `soil`, the Upper and Cold
stone floor, the Ember floor) beside the person with the ground shadow, each rare beside its base
creature, and a comparison row of every approved C1 to C3 creature and the four new ones. `c1`, `c2`
and `c3` output is byte for byte unchanged. `px lint`: zero palette faults on all four.

Burrmouse gait and layout as C1 to C3: frames 0 and 2 contact, 1 and 3 passing with the body up 1 px
(1 lifts the right or front feet, 3 the left or back ones), 2 px stub legs, feet on row 15, column 15
empty in the side view. Ramps (all core, no blue, purple or red): `post` 0 outline, `timber` 0 to 3
fur (shade, base, light, inner ear and belly), `void` 0 eyes and nose, `post` 2 and 3 tail, `moss` 1
and 2 burrs as 5 px pluses (top and left tips lit), used on the back, flanks and head.

Rares are index maps over the approved sheets, nothing else moves (`REMAP` in the seed):

- Golden Gloop: `leaf` 0 to 4 become `gold` 0 to 4, `leaf` 5 becomes `limewash` 5; eyes kept.
- Glimmer Nibbler: glass body and `azure` outline kept. Frost tuft tips (`limewash` 6 over a
  `limewash` 4) become `gold` 4 and their stems `gold` 3; the other `limewash` 4 (back patches, paws)
  become `glass` 3 facets. Eyes (`limewash` 6 with no `limewash` 4 below) stay.
- Ember Lantern: `bark` 1 wing body to `roof` 3, `cloth` 1 veins to `bark` 2, `roof` 3 wing edges to
  `amber` 3, `amber` 1 body outline to `amber` 3, `amber` 3 to `gold` 3, `gold` 3 to `gold` 4, `gold` 4
  to `limewash` 5. Head `stone` and outline `void` kept.

Sparkle (repeatable rule in `sparkle()`): per cell, anchored on the drawn body pixel nearest 3 px in
and down from the body's top left corner; frames 0 a 3 by 3 plus (5 px), 1 one dot, 2 the plus one px
down and right, 3 off. Colour `limewash` 5 (`limewash` 6 on the nibbler). It only paints pixels
already drawn, so nothing floats outside the body.

Judgement calls: `post` and `timber` for the mouse (a warm brown against the red brown woods floor
is the lowest contrast of the set, check at review); burrs are moss rather than a brown so they read
as seed heads; the gold nibbler tufts make it a gem creature without a new ramp.

Weak spots for the shape pass (burrmouse):

- The burrs are identical plus shapes in a ring, so the mouse reads as wearing a wreath; vary
  sizes and make some spiky silhouette bumps.
- The down and up views are a round bear-like head with ear discs; the face is a few dots, no
  whiskers or snout. The up view has a plain back and a 2 px tail.
- The side view reads as a dog or deer (long legs, ear high); the body wants to be rounder and
  lower, and the tail longer and thinner.
- Low contrast against the woods floor in the mid browns.

For the review (rares):

- Golden Gloop: do the gold steps read as a gilded Gloop and not as a plain yellow blob; the eyes are
  dark green-black on gold.
- Glimmer Nibbler: do gold tufts and glass 3 facets read as crystal; the body is unchanged, so
  the difference from the Frostnibbler is small at 1x.
- Ember Lantern: is the body bright enough against the Lanternmoth, and are the lit wing edges
  too similar to the body glow.
- Sparkles: the plus on frames 0 and 2 may be too faint on the already pale parts (gloop highlight,
  nibbler body); judge the twinkle in the GIFs.

## Built: C4b burrmouse shape pass (2026-12-21)

`burrmouse.png` was redrawn by hand with `px` in `art-source/creatures/burrmouse-shape-c4b.py` (typed grids
per part: body, head, ears, feet, tail, burr stamps; composed per frame, written through
`px.write_indexed`) and is now the source. `creature-seed-c4.py` freezes per sheet: `FROZEN =
{"burrmouse": True, "rares": False}`, so the seed no longer writes the burrmouse but still writes the three
rares (byte for byte unchanged). `review.py c4 c4-woods-rares-shape.png` writes
`art-source/build/review/c4-woods-rares-shape.png` beside the seed image; `c1` to `c3` output unchanged.
`px lint`: zero palette faults. Layout unchanged (4 by 3, 16 by 16: down, up, right).

- **A mouse, not a cub:** smaller and lower than the seed (down view 12 rows tall, body 12 wide, ears 14; less mass than the Pebbleback). Big
  round thin ears set high with a pink inner ear, small void eyes set wide on the sides of the head, a
  muzzle that narrows to a pink nose (down view), a pointed snout with the nose at the tip and one big ear
  (side view). The up view shows the backs of the ears, the back of the head over a shade seam and a
  round back with a darker rump.
- **Tail:** a long 1 px tail in `skin` 3: in the side view it trails from the low rump, along the floor
  and curls up at the tip; in the up view it runs down from the rump and swings out to one side; in the
  down view a 3 px tip peeks out at the right. It sways with the step.
- **Burrs:** four stamps (3 by 3, 2 by 2 with spikes up and out, 2 by 2 with one spike, a tiny one), a
  core lit top left (`moss` 3 and 2) shading to `moss` 0, with 1 px `moss` 1 spikes set off the corners
  that break the outline (olive, so they read on the red brown floor). Placed unevenly: a big clump on a
  shoulder or the back, one on the haunch or flank, one on the head; none on the ear or the tail.
- **Side view:** short legs (2 rows) tucked under a low rounded body, the snout forward, the tail behind
  and up. Column 15 empty.
- **Gaits:** frames 0 and 2 contact, 1 and 3 passing with the body up 1 px (1 lifts the right or front
  foot, 3 the left or back one), feet on row 15. In the down and up views frames 0 and 2 differ: one foot
  is forward (2 rows) and the other back (1 row), swapped; the chest paws and the tail sway too.

Ramps: `post` 0 outline, `timber` 1 to 4 fur (shade, base, light top left, muzzle and belly), `skin` 3
inner ear, paws and tail, `skin` 2 nose, `void` 0 eyes, `moss` 0 to 3 burrs. No blue, purple or red.
The fur moved lighter than the seed (`timber` 2 base instead of `timber` 1), so the mouse stands off the
dark `soil` floor.

Weak spots left for the independent review:

- Side view: the big back burr covers much of the body at 1x, so the mouse reads as a mossy lump with a
  head; the body is short (head and body about 10 px).
- Down view: the shoulder and flank burrs sit level with the chest and can read as green mittens; the
  chest paws are 1 px and barely show; the chin outline makes a dark band over the chest.
- Up view: the ear backs are small and read a little like handles; the tail is faint against the floor
  where it crosses the feet.
- Burr spikes are 1 px and only partly read as hooks at 4x; no whiskers yet (hand marks).
- Hand marks (C4d): eye glints, whiskers, a nose glint, fur ticks on the back, spike hooks and seed
  specks on the burrs.

## Built: C4c independent review (2026-12-21)

Independent review of the C4b burrmouse and the three C4a rares, crop by crop at 8x and 12x, at 4x on
their band floors beside the person, and beside their base creatures and the approved C1 to C3 row.
Fixes in `art-source/creatures/creature-review-c4c.py` (the C4b parts plus the fixes for the burrmouse,
revised index maps for the rares, written through `px.write_indexed`); the PNGs are the source after it.
`creature-seed-c4.py` is now frozen for all four sheets (`FROZEN = {"burrmouse": True, "rares": True}`).
Review image `art-source/build/review/c4-woods-rares-review.png` beside the seed and shape images; GIFs
`c4-<name>.gif` (git-ignored). The c1, c2 and c3 review PNGs are byte for byte unchanged (md5). Layout
and file names unchanged.

- **Findings, worst first:**
  1. Burrmouse side view: the big back burr and the haunch burr covered all of the body behind the head,
     so it read as a mossy lump with a head; a dark outline column ran down between head and body.
  2. Golden Gloop read as butter or cream, not gilded: the body sat on `gold` 3 and 4, the two palest
     steps, so the metal had no dark to bright range and the sparkle was lost on it.
  3. Glimmer Nibbler read as the Frostnibbler at 1x: the same lavender glass body, only the tufts
     changed; the sparkle (`limewash` 6) was faint on the pale glass.
  4. Burrmouse down view: a big burr on the left shoulder and a small one on the right flank sat at hand
     level, a pair of green mittens; the 1 px chest paws did not show; the chin outline plus the burr's
     `moss` 0 made a dark band under the muzzle.
  5. Burrmouse up view: the ear backs hung off the head on a 1 px outline join (handles), and two big
     burrs on the flanks repeated the mittens.
  6. Ember Lantern: the lit wing edges (`amber` 3) were the same colour as the body outline, so the
     wings and the glow ran together in the level frames.
  7. Burr spikes read as dots more than hooks at 4x (left for the hand marks).
- **Fixed:**
  - Side view: the body is longer and starts at column 2 (head and body 13 px); one middle burr rides the
    top of the back with its spikes breaking the outline, a tiny one sits on the haunch, the brow one
    stays. The head's back outline where it lies over fur becomes `timber` 1 shade (a neck, not a
    seam). The tail leaves the low rump and curls down to the floor, swaying with the step. Back feet
    moved with the body; column 15 stays empty.
  - Down view: a middle burr high on the left shoulder, a small one on the crown, a tiny one low on the
    right hip (no matched pair); chest paws 2 px each under the chin, one rising 1 px against the
    stepping foot; the chin row is `timber` 1 inside the outline ends, so no dark band.
  - Up view: the ear backs are round and joined to the head over two rows, shaded on the far side; burrs
    fewer and nearer the middle (middle on the back, small on the rump, tiny on the head); the tail runs
    between the feet and swings out.
  - Golden Gloop map: `leaf` 0 to `gold` 0, 1 to `amber` 1, 2 to `gold` 1, 3 to `gold` 2 (body), 4 to
    `gold` 3, 5 to `limewash` 6 (a white glint). Eyes and mouth kept.
  - Glimmer Nibbler map: the gem facets as C4a, then the body `glass` 0 to 3 becomes `water` 4 to 7 (ice
    cyan) and the `azure` 0 outline `water` 1, so it reads as crystal and apart from the lavender
    Frostnibbler at 1x, still a cold band colour; gold tufts kept.
  - Ember Lantern map: wing body `bark` 1 to `roof` 2 (deep ember), veins `cloth` 1 to `roof` 1, wing
    edges `roof` 3 to `roof` 4 (orange red, apart from the gold body); the body glow as C4a with the top
    step now `limewash` 6.
  - Sparkle: the C4a rule kept (plus on 0 and 2, dot on 1, off on 3), all three in `limewash` 6, and where
    the plus lies on pale pixels its four diagonal corners take a darker step of the body (`gold` 1,
    `water` 4, `amber` 3), so the twinkle reads on the pale gloop, ice and glow.
  - Gaits checked in code: frames 0 and 2 differ and 1 and 3 differ in all three burrmouse rows, 1 and 3
    ride 1 px up, feet on row 15, the side view keeps column 15 empty. `px lint`: zero palette faults on
    all four sheets; outline counts are informational as before.
- **Judgement calls:** the Glimmer Nibbler changes hue (ice cyan) rather than only gaining facets, since
  ruling 4 asks for a recolour that reads at 1x and the facets alone did not; the Golden Gloop body is the
  mid gold (`gold` 2), darker than the C4a seed, for a metal read on the grey floor.
- **Left for the C4d hand marks round:** burrmouse eye glints, whiskers, a nose glint, fur ticks on the
  back, hooked spike tips and seed specks on the burrs, a lighter edge on the up view's rump; a hand placed
  shine line on the Golden Gloop (a second small highlight on the lower right edge); a facet edge or two on
  the Glimmer Nibbler's body; wing spots and a soft fringe on the Ember Lantern as on the Lanternmoth.

## Built: C4d hand marks (2026-12-21)

Hand marks on the four C4c sheets, single pixels set through `px.write_indexed` by
`art-source/creatures/creature-marks-c4d.py`, each target checked against its expected old colour and
placed per frame so it follows the body through the 1 px bob. Layout, silhouettes, gaits and sparkles
unchanged; no new palette step. `px lint`: zero palette faults on all four. Review image
`art-source/build/review/c4-woods-rares-marks.png`; the c1, c2, c3 and earlier c4 review PNGs are byte for
byte unchanged (md5).

- **Burrmouse:** eye glints are lighter fur (`timber` 4) beside the single dark eye pixel (down: above the
  left eye and top left of the right; side: top left of the eye), since a glint cannot sit on a 1 px eye.
  Nose glint `skin` 3 on the nose (down and side). Two `timber` 4 whisker pixels on the side muzzle (none in
  the down view, where there is no clear spot). Fur ticks: `timber` 1 and 3 or 4 flecks on the flanks,
  shoulder and crown in all three views. Burrs: a one pixel hooked tip `moss` 1 beyond a spike (crown in
  the down view, left in the up view, back in the side view) and `timber` 1 seed specks inside the burrs.
  Up view rump: `timber` 3 on the left edge and the lowest left pixel.
- **Golden Gloop:** a second shine on the lower right, a `gold` 4 and a `gold` 3 pixel on a diagonal, in
  each frame (frame 2 on its right shoulder).
- **Glimmer Nibbler:** a light facet edge (`water` 7, two pixels) on the left of the body or head and a
  dark one (`water` 4, two pixels) on the right, in all three views.
- **Ember Lantern:** a `amber` 3 spot on each wing, following the wing through the flap, and a soft fringe
  of two to four outer edge pixels `roof` 4 to `roof` 3, as on the Lanternmoth.
- **Weak spots for the owner's look:** burrmouse eye glints are one lighter fur pixel and hardly read at
  1x; the hook tips are one pixel and show at 4x or larger; the up view ticks add some noise to the back;
  the Golden Gloop shine is subtle; the Lantern fringe is a darker notch rather than a light one and is the
  least visible mark. One fix round made: the Gloop shine's first pixel went from `gold` 3 to `gold` 4.

## Approved: C4 burrmouse and rares (owner, 2026-12-21)

The owner approved the burrmouse and the three rares as drawn, with the C4d marks as placed: the
burrmouse (woodland browns mouse with a pink inner ear, a long thin tail and uneven moss burrs), the
Golden Gloop (gold ramp with a white glint), the Glimmer Nibbler (ice cyan `water` body with gold
tufts, a hue change from the lavender Frostnibbler) and the Ember Lantern (gold body, deep red wings
with rims). Every creature in note 141 is now drawn; C5, the hook-up into the game, is next.

## C5 hook-up: the design check (2026-12-21)

Checked against the code before the build. Already built, so C5 does not touch them: the rare spawn
odds (`applyRares`), the Burrmouse's place in the woods and its `dasher` behaviour (note 73), the
generic blob fallback. The rulings above stand; these details fill what they left open.

1. **Export.** `export_glimpse.py` gets a `creatures()` step like `animals()`: one sheet per kind,
   `art/creatures/<kind>/creature-<kind>.png` with its name file, keys `creature-<kind>-<pose>`.
   Walkers `down-0..3`, `up-0..3`, `right-0..3` (the source row order); loopers `loop-0..3`; the
   crab adds `sleep-0`. Source names differ from the game ids for two: `blue-gloop.png` is
   `gloop-blue`, `ember-gloop.png` is `gloop-red`. The old `creatures.png` keeps only the generic blob.
2. **Facing of the walkers** comes from the drawn movement, not `face` (which always points at the
   player, even while it wanders away). Standing still in a wind up, it faces the player; in the step
   back after a hit it keeps its facing. A small dead zone stops flicker on diagonals.
3. **Walk frames** advance with the distance walked, and stand on frame 0 when still. The Icicle Hopper
   runs its four frames over each hop.
4. **Loopers** run on a clock, since the Cave Bat has no speed and must still flap: wings always beat,
   faster in a chase or dash. A Gloop plays its hop while it moves and its rest frame while still.
   Loopers mirror to the player's side.
5. **Sleeping crab:** `sleep-0` at full alpha while it plays dead. The 0.55 fade and the rare gold tint
   go. The wind up swell, orange blink, white flash and the fade after a hit stay.
6. **Old Digger:** `"tall": true` in `creatures.json`. The health bar sits above the drawn height, and a
   swing or shot reaches any point of its body, not only its feet. Walking and its own reach are unchanged.
7. **Ground shadow:** each creature gets the `FollowShadow` the farm animals have, narrower for a small
   Gloop, hidden and destroyed with its sprite.
8. **Guests:** the `creatures` message carries no state today, so a guest would never see the crab asleep,
   and already misses the wind up warning. Rows gain an optional `state` and `face`, message only, never
   saved; a missing or unknown value reads as today.
9. **Small Gloops** keep the built 0.65 scale.

Packages: **C5a** export, loader, poses, shadow and the tall body (points 1 to 7); **C5b** the guest
rows (point 8). Then a floor in each band and the woods are looked at in game.

## Built: C5a, the pictures in game (2026-12-21)

Points 1 to 7 and 9 of the design check. `export_glimpse.py` (`creatures()`) writes one sheet a
kind under `art/creatures/`; the old sheet keeps only the generic blob. `src/core/creature-pose.ts`
picks the frame and mirroring, and the scene keeps its memory and the ground shadow beside each
sprite. The Old Digger is `"tall"`. `scripts/playtest/creature-look.mjs` draws all 18 kinds and
writes `art-source/build/review/c5-*.png`.

Judgement calls:

- A walker or Gloop counts as standing after 150 ms without moving, longer than the gap between a
  guest's messages, and walks a frame every 4 pixels.
- A Gloop's hop runs its four frames at 75 ms each from when it sets off. Moths and the bat hold a
  frame 160 ms, 90 ms in a chase or dash.
- A tall body is tried at five points up its line and the nearest that the swing or shot reaches
  counts, so the arc and the sling's line work at any height.
- The health bar sits 40 pixels above the Old Digger's feet and does not move with the wind up swell.

The owner approved the look and the movement in game on 2026-12-21.

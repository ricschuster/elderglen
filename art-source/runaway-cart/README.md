# Runaway Cart art (note 171)

The goat and its mine cart for the second lantern box. Drawn on the shared palette.
`python3 scripts/art/export_cart.py` packs `play/`, `things/`, `scenery/` and the top bar icons of
`box/` into `art/cart/`, which the game loads when the box is opened (`src/scenes/cart-art.ts`).
Run it again after a picture changes. The PNGs in `play/` are the source: `seed.py` made the drafts (frozen) and
`hand.py` is the hand pass over them. Both refuse to overwrite a picture without `--force`. Never force
them: a later review changed the PNGs themselves (tumble, look, hay, fast and fall).

Review pictures: `python3 art-source/runaway-cart/review.py` writes `cart-goat-sheet.png` and
`cart-goat-moves.gif` to `art-source/build/review/`.

## The anchor

Every picture except the wheels is a 64 x 56 frame with one shared anchor, **(32, 52)**: the cart's
bottom centre on the rail (the first row below the picture). Draw them all at the same spot and
swap them freely. Tilt and squash about the anchor, with goat, cart and wheels together.

Draw order: `cart-back`, goat, `cart-front`, the two wheels.

## Pictures (`play/`)

| Files | Frame | Order, duration |
| --- | --- | --- |
| `cart-back`, `cart-front` | 64 x 56 | still; the tub is 32 wide, its rim 19 above the rail |
| `wheel-0` to `-3` | 11 x 11 | loop while rolling, one step per 2 pixels of road; backwards is 3 to 0 |
| `wheel-fast-0`, `-1` | 11 x 11 | blurred spokes, loop, about 50 ms each, from 3 pixels of road a frame (at 60 frames a second, so 180 pixels a second) |
| `cart-crash` | 64 x 56 | still, upside down with a wheel off; replaces cart and wheels |
| `goat-ride-0`, `-1` | 64 x 56 | loop, about 240 ms each |
| `goat-crouch` | 64 x 56 | optional, one short beat at the take-off; the jump must not wait for it |
| `goat-rise`, `goat-top`, `goat-fall` | 64 x 56 | still, by the cart's speed up or down |
| `goat-land-smooth` | 64 x 56 | still, about 400 ms |
| `goat-land-hard` | 64 x 56 | still, about 300 ms |
| `goat-eat-0`, `-1` | 64 x 56 | a carrot: 0 once for 160 ms, then 1 and `goat-ride-0` in turn |
| `goat-eat-pie-0`, `-1` | 64 x 56 | a pie, the same way |
| `goat-fast-0`, `-1` | 64 x 56 | loop, about 160 ms each |
| `goat-tumble-0` to `-3` | 64 x 56 | 0 to 2 in the air, 160 ms each, then 3 sitting, held |
| `goat-look-0`, `-1` | 64 x 56 | 0 held, 1 (a blink) for about 160 ms |
| `goat-hay-0` to `-2` | 64 x 56 | 0 head down in the hay, 1 a mouthful, 2 chewing; about 300 ms each |

The wheel's anchor is its centre pixel, (5, 5), for `wheel-fast-` too. To stop the two sets flickering
at the limit, go back to `wheel-0` to `-3` only below about 2.7 pixels a frame. In the cart's frame the wheels' centres are at
(24, 46) and (40, 46), so their top left corners are at (19, 41) and (35, 41).

Without the cart (tumble, look, hay) the anchor is the ground under the goat. The mouthful and the dark
hollow in the heap behind the head are part of all three `goat-hay-` pictures, so use them only between
`hay-wagon-back` and `hay-wagon-front`, at the place given below.

## The track and the things on it (`things/`)

Made the same way: `things_seed.py` drew the drafts (frozen), `things_hand.py` is the hand pass,
`things_kit.py` holds the shared helpers. The PNGs are the source and both scripts refuse to
overwrite them without `--force`. Never force them: a later review changed the PNGs themselves (dust,
steam, `signal-passed`, `chain-hook`, `hay-wagon-front`), and the `hang-`, `chain-strain-`, `trough-` and
`finish-` pictures exist only as PNGs. `python3 art-source/runaway-cart/things_review.py` writes
`cart-things-sheet.png` and `cart-things-scene.png` to `art-source/build/review/`; its `Scene` class
shows how every picture is placed.

Anchors are pixel columns and rows in the picture, counted from 0 at the top left. "The line" is the
rail's y: the first row below the cart. All light comes from the upper left, so never mirror a picture.

### Track

| Files | Size | Anchor | Use |
| --- | --- | --- | --- |
| `rail`, `rail-bell` | 16 x 4 | row 0 on the line | a strip, repeats along x; the bell track's is golden |
| `sleeper-*` | 11 x 7 | (5, 0) on the line | `down-2`, `down-1`, `level`, `up-1`, `up-2`, one every 11 pixels |
| `plank-*` | 11 x 7 | (5, 0) on the line | the same five, paler, for the water wheel's landings; not for hanging track |
| `track-end-left` | 6 x 12 | (1, 4) on the track's first point | the light edge faces the gap |
| `track-end-right` | 6 x 12 | (5, 4) on the track's last point | the light edge faces the gap |
| `trestle-top` | 15 x 9 | (7, -6): 6 below the line | |
| `trestle-post` | 7 x 16 | (3, 0) | repeats downwards, the first 15 below the line |
| `trestle-foot` | 13 x 6 | (6, 0) | only where the ground is in the picture |
| `trestle-brace` | 47 x 32 | (23, 0), halfway between two posts | fits posts 54 apart (3 tiles), now and then |
| `bell-hinge` | 11 x 8 | (4, 2) on the near end of bell track | over the rail; turn the track about it |

**Laying a strip** (`strip` in `things_kit.py`): for each pixel column take the strip's next column and
put it at the rounded height of the line. Never rotate the strip: this keeps the bright edge whole at
any slope. Lines steeper than 45 degrees (spokes, the arm) go by rows instead, with the strip's rows
as columns.

**Sleepers:** the slope, held between -0.5 and 0.5, times 4 and rounded, picks the picture (0 is `level`).
Draw order: trestles, sleepers, rail, ends. Bell track that is not there yet: the same pictures, faint.

### Hanging track

It sinks under the cart, so it looks worn from afar: rusty iron ends where safe track has gold, grey
cracked planks with holes between them, a duller rail on a rusty foot. Use the `hang-` pictures for
every piece that hangs on chains, and only there.

| Files | Size | Anchor | Use |
| --- | --- | --- | --- |
| `hang-rail` | 16 x 4 | row 0 on the line | a strip, laid like `rail` |
| `hang-plank-*` | 11 x 9 | (5, 0) on the line | the five slopes of `sleeper-*`, split down the middle |
| `hang-plank-broken-*` | 11 x 9 | the same | the same five, half of the plank gone |
| `hang-end-left` | 6 x 12 | (1, 4) on the track's first point | in place of `track-end-left` |
| `hang-end-right` | 6 x 12 | (5, 4) on the track's last point | in place of `track-end-right` |
| `chain` | 6 x 12 | (3, 0) | repeats upwards from the hook to the top of the picture |
| `chain-hook` | 10 x 12 | (5, 10) on the line at the piece's end | its clamp is rusty too |
| `chain-strain-0`, `-1` | 17 x 20 | (8, 10) on the chain | loop, 100 ms each, the last 500 ms before the snap |
| `chain-snap-0`, `-1` | 17 x 20 | (8, 10) on the chain | once, 80 ms and 120 ms |

**Planks:** the places stay 11 pixels apart. Of every three, the first gets `hang-plank-`, the second
`hang-plank-broken-`, the third stays empty. Count by the place in the world, so nothing changes as the
picture moves.

**The chain breaks:** `chain-strain-` stands in place of one `chain` picture, so leave that one out. Its
top left corner is 5 left of and 4 above the corner of the one left out. Take the one whose top row is 58 above the
line: there the goat does not cover it. `chain-snap-` follows at the very same spot; the chain above it stays
for those 200 ms, the chain below it goes. Both chains of a piece do this together.

### Water wheel

The rim stands still and only the spokes, clasps and buckets go round, so the light stays right and
nothing shimmers. Draw order: spokes, rim, small buckets, clasps, arm, hub, `bucket-big-back`, goat and
cart, `bucket-big-front`, water, trough, splash.

| Files | Size | Anchor | Use |
| --- | --- | --- | --- |
| `wheel-rim-54`, `-59`, `-65`, `-76`, `-81`, `-86` | 2r + 9 square | (r + 4, r + 4) on the hub | the name is the radius in pixels, one for every wheel in the rides |
| `wheel-spoke` | 16 x 4 | row 1 on the line | a strip from hub to rim, eight of them |
| `wheel-arm` | 16 x 5 | row 2 on the line | a strip from the hub to the big bucket's pin |
| `wheel-hub` | 19 x 19 | (9, 9) | |
| `wheel-clasp` | 7 x 7 | (3, 3) on the spoke's end | |
| `bucket-small` | 14 x 9 | (7, -2): 2 below the spoke's end | always level |
| `bucket-big-back` | 52 x 76 | (26, 62): floor centre on the line | far wall and iron bail; its pin is 55 above the floor |
| `bucket-big-front` | 52 x 24 | (26, 0): floor centre on the line | the bright floor edge (48 wide) and the tub |
| `water-0` to `-2` | 36 x 12 | row 2 on the water line | repeats along x, loop, 160 ms each |
| `splash-0` to `-2` | 27 x 18 | (13, 17) on the water | 90 ms each, when a bucket meets the water |

**The trough** holds the water up: a wooden mill trough on legs, the wood of the trestles. `w` is the water line
(hub + r - 2), `hx` the hub; the water runs from `hx - r - 10` up to `hx + r + 10`. Places are top left corners.

| Files | Size | Top left at | Use |
| --- | --- | --- | --- |
| `trough-leg` | 7 x 16 | (leg - 3, w + 23) | repeats down to the foot of the picture |
| `trough-mid` | 36 x 15 | (as the water, w + 4) | the front boards, repeats along x in the same places as `water-`, the last one moved back too |
| `trough-leg-top` | 11 x 20 | (leg - 5, w + 3) | a batten over the boards with its bracket, one at each leg |
| `trough-left` | 9 x 26 | (hx - r - 15, w - 5) | the end board, 5 outside the water |
| `trough-right` | 9 x 26 | (hx + r + 6, w - 5) | the same on the right |

The legs' middles are `hx - 27` and `hx + 27`; from `wheel-rim-76` up also `hx - 81` and `hx + 81`. One
`trestle-brace` fits between the middle two, top left at (hx - 23, w + 24). All of it is still. Draw it after the
water and before the splash, in this order: brace, `trough-leg`, `trough-mid`, `trough-leg-top`, the two ends.
Five rows of water stay in sight, and the boards hide the small buckets as they dip.

The big bucket travels with the cart. With `f` the share of the wheel's span the cart has crossed, the
bucket's centre is at `x0 + 20 + f * (width - 40)` pixels and its floor at the height the rules give. So
it waits at the near end, the cart rolls in, and it stops at the far end. Turn the spokes clockwise
always: the bucket goes over from left to right, also on a wheel that lowers it.

### Bells, posts, food

| Files | Size | Anchor | Order, duration |
| --- | --- | --- | --- |
| `bell-still` | 35 x 42 | (17, 13), the pivot, 19 above the bell's place in the rules | still |
| `bell-rung` | 35 x 42 | the same | once, 120 ms, at the hit |
| `bell-swing-0` to `-2` | 35 x 42 | the same | after the hit 0, 1, 2, 1 and round, 110 ms each, for about 2 s |
| `signal-wait` | 33 x 52 | (9, 51): the row above the line | still, red lamp, arm down |
| `signal-turn-0`, `-1` | 33 x 52 | the same | once, 80 ms each |
| `signal-passed` | 33 x 52 | the same | still, green lamp, green arm up |
| `carrot-0`, `-1` | 11 x 18 | (5, 9) on its place | loop, 350 ms each |
| `carrot-pop-0` to `-2` | 23 x 15 | (11, 7) on its place | once, 60 ms each |
| `pie` | 24 x 12 | (12, 5) on its place | still |
| `pie-ledge` | 30 x 12 | (15, -6): 6 below the pie's place | still, stays when the pie is gone; draw it first |
| `pie-steam-0` to `-2` | 14 x 7 | (7, 13): above the pie's place | one curl, off the middle; loop, 250 ms each, half clear |
| `pie-pop-0` to `-2` | 31 x 17 | (15, 8) on its place | once, 80 ms each |

The signal post and the wagon stand on the line: their last row is the one just above it.

### The finish

A wooden gate for every ride but the last, which has the hay wagon. The cart goes through it, past the near post
on the left and in front of the far post on the right.

| Files | Size | Anchor | Order, duration |
| --- | --- | --- | --- |
| `finish-back` | 72 x 76 | (36, 76): ground centre on the line | still: far post, beam, roof, chequered board |
| `finish-front` | 72 x 76 | the same | still: the near post |
| `finish-flag-0`, `-1` | 30 x 24 | (24, 92): top left at 24 left of the gate's middle, 92 above the line | loop, 220 ms each; stands on the near post |

Draw order: track, `finish-back`, goat and cart, `finish-front`, flag. The gate needs level track for 30 pixels
on both sides of its middle. Its feet stand on the row just above the line, like the signal post.

### Dust, sparks, the hay wagon

| Files | Size | Anchor | Order, duration |
| --- | --- | --- | --- |
| `dust-0` to `-2` | 21 x 12 | (10, 11) on the row above the line | once, 80 ms each, alpha 0.85, 0.65 and 0.4 |
| `spark-0`, `-1` | 7 x 7 | (3, 3) | once, 60 ms each |
| `star-0`, `-1` | 13 x 13 | (6, 6) | a smooth landing: 0 for 120 ms, 1 for 80 ms |
| `hay-wagon-back`, `-front` | 96 x 62 | (48, 62): ground centre on the line | still; the goat goes between them |
| `straw-0` to `-2` | 49 x 32 | (24, 31) | once, 90 ms each, from the wagon's (74, 22) |

In the wagon the goat's anchor, (32, 52) in its own frame, goes on the wagon's pixel (44, 43). The front
heap stays below the mouthful in all three `goat-hay-` pictures.

## The scenery (`scenery/`)

A look of its own for each ride. Made the same way: `scenery_seed.py` drew the drafts (frozen),
`scenery_hand.py` is the hand pass, `scenery_kit.py` holds the shared helpers. The PNGs are the source and
both scripts refuse to overwrite them without `--force`. Never force them: a later review changed the PNGs
themselves (foam, crags, nook, cave and gorge wall, glow, day sun, moon, pillar, skies, shelf), and the scripts
would bring the old pictures back. `python3 art-source/runaway-cart/scenery_review.py`
writes `cart-scenery.png` (2x) and `cart-scenery-1x.png` to `art-source/build/review/`; with `pieces` it also
checks every strip for a seam. Its `Ride` class shows how the pictures are placed.

The rule: the track, the carrots and the gaps are always easier to see than anything here. So nothing is
carrot orange or rail white, and nothing is a long level line. Keep it so when placing pieces: no lit
piece (lantern, crystal, sun) on the road itself.

### How the layers move

"Speed" is the share of the camera's movement, the same number for left and right and for up and down.
Three kinds of layer:

- **Sky:** stands still, fills the 384 x 216 picture.
- **Wall:** repeats in both directions, so it works at any height.
- **Strip:** repeats along x. Its height on the screen is the "row" in the table for its top edge, moved by
  the camera's height times the speed, and held within 30 pixels of that row, so a long drop never pushes
  it out of the picture. Fill from its last row down (or from its first row up, for a strip from the
  roof) with the colour given.

Draw in the order of the table, pieces with the layer they name, then the play layer.

| Ride | Picture | Size | Kind, speed | Row | Fill |
| --- | --- | --- | --- | --- | --- |
| 1 Pit Head | `pit-sky` | 384 x 216 | sky | | |
| | `pit-far` | 512 x 110 | strip, 0.1 | 62 | down `azure 1` #25337a |
| | `pit-near` | 512 x 80 | strip, 0.3 | 128 | down `azure 0` #14144c |
| 2 Long Drop | `drop-sky` | 384 x 216 | sky | | |
| | `drop-far` | 512 x 130 | strip, 0.08 | 52 | down `shoal 0` #323e5c |
| | `drop-mist` | 384 x 60 | strip, 0.15 | 128 | down `shoal 0` #323e5c |
| | `drop-near` | 512 x 110 | strip, 0.3 | 138 | down `azure 0` #14144c |
| 3 Water Wheels | `gorge-wall` | 384 x 216 | wall, 0.1 | | |
| | `gorge-far` | 384 x 216 | wall, 0.25 | | |
| | `gorge-near` | 384 x 84 | strip, 0.4 | 150 | down `sage 0` #16242e |
| 4 Bell Line | `hall-wall` | 384 x 216 | wall, 0.12 | | |
| | `hall-pillar` | 384 x 216 | wall, 0.35 | | |
| 5 Hanging Track | `cave-wall` | 384 x 216 | wall, 0.12 | | |
| | `cave-top` | 384 x 92 | strip from the roof, 0.25 | -14 | up `root 0` #2a0c3d |
| | `cave-low` | 384 x 84 | strip, 0.35 | 150 | down `water 0` #070b42 |
| 6 Last Mile | `mile-*-sky` | 384 x 216 | sky | | |
| | `mile-*-far` | 512 x 96 | strip, 0.06 | 90 | down, see below |
| | `mile-*-mid` | 512 x 96 | strip, 0.15 | 118 | down, see below |
| | `mile-*-near` | 384 x 80 | strip, 0.35 | 160 | down, see below |
| 7 Root Cellar | `cellar-wall` | 384 x 216 | wall, 0.15 | | |
| | `cellar-low` | 384 x 72 | strip, 0.35 | 158 | down `post 0` #3d2623 |
| | `cellar-top` | 384 x 84 | strip from the roof, 0.35 | -6 | up `post 0` #3d2623 |

**The Last Mile's light.** Every `mile-` picture comes three times, pixel for pixel in the same places: `day`
(late afternoon), `gold` and `dusk` (sunset). Draw one set and the next one over it with rising alpha:
`day` to `gold` from 25 to 50 percent of the ride, `gold` to `dusk` from 65 to 90 percent. Only the sun
moves as well: its top at row 14, 44 and 74. It is drawn after the sky and before `far`, so it sinks behind the hills.

| Fill | `far` | `mid` | `near` |
| --- | --- | --- | --- |
| `day` | `shoal 2` #728b9e | `sage 2` #53787a | `sage 1` #2f4a52 |
| `gold` | `limewash 1` #72627a | `linen 0` #704360 | `limewash 0` #484057 |
| `dusk` | `limewash 0` #484057 | `wool 0` #332433 | `sage 0` #16242e |

### Single pieces

Placed now and then, one or two in the picture at a time, at the speed of the layer named. "Foot" means the last
row stands on that layer's ground, a few pixels into it.

| Files | Size | Layer | Use |
| --- | --- | --- | --- |
| `pit-tower` | 72 x 112 | before `pit-near` | the winding tower, once near the start; foot |
| `pit-shed`, `pit-heap` | 58 x 40, 64 x 24 | `pit-near` | foot |
| `drop-moon` | 64 x 64 | sky | once, top right, behind everything |
| `drop-cloud` | 96 x 22 | `drop-far` | may drift, 2 pixels a second |
| `drop-spire` | 48 x 120 | before `drop-near` | foot hidden by the strip |
| `drop-hut` | 56 x 44 | before `drop-near` | on a crag of its own, foot hidden |
| `gorge-fall-0` to `-2` | 20 x 48 | `gorge-wall` | repeats down to the foot of the picture, behind the boulders; loop, 110 ms each |
| `gorge-lip` | 36 x 14 | `gorge-wall` | over the top of a fall, 8 left of it and 8 above; a fall from above the picture needs none |
| `gorge-foam-0` to `-2` | 48 x 20 | `gorge-wall` | right after its fall, before `gorge-far` and `gorge-near`; see below; loop, 140 ms each |
| `gorge-fern` | 44 x 34 | `gorge-far` | hangs from the top of the picture or from rock |
| `hall-lantern`, `hall-rod` | 17 x 30, 3 x 16 | `hall-wall` | the rod repeats upwards from column 7 of the lantern |
| `hall-glow`, `hall-glow-core` | 63 x 63, 35 x 35 | with the lantern | soft light, drawn first: alpha 0.22 and 0.3, middle on the flame (8, 14); let it breathe by 0.04 over 2 s |
| `hall-banner`, `hall-face` | 24 x 56, 64 x 84 | `hall-wall` | on the bare wall; the face at most twice in a ride |
| `cave-crystal-0` to `-2` | 48 x 44 | `cave-wall` | 0 for about 2 s, then 1 and 2 for 120 ms each |
| `cave-shard-0` to `-2` | 20 x 20 | `cave-low` | the same, at another moment |
| `cave-glow` | 63 x 63 | with the crystal | drawn first, alpha 0.25, 8 left of it and 14 above |
| `cave-pillar` | 40 x 96 | `cave-wall` | repeats up and down through the picture |
| `mile-*-sun` | 48 x 48 | after the sky | see above |
| `mile-*-farm` | 64 x 44 | before `near` | foot |
| `mile-*-scarecrow`, `-pines` | 30 x 40, 52 x 60 | `near` | foot |
| `cellar-shelf` | 72 x 72 | `cellar-wall` | a niche in the earth; keep it off the height of a row of carrots if you can |
| `cellar-lamp`, `cellar-glow` | 17 x 30, 63 x 63 | `cellar-wall` | as in the hall, with `hall-rod` and `hall-glow-core` |
| `cellar-sacks`, `cellar-barrel` | 64 x 36, 34 x 40 | `cellar-low` | foot |

**The foam** goes sideways with its fall (14 left of it, speed 0.1), but up and down with the boulders: its top
row is always 32 below the top row of `gorge-near`. So the boulders hide its lower edge at any height.

### What holds the bells and pies up

In the play layer, at full speed, drawn before the track. Places are from the bell's pivot and the pie's place to the
picture's top left corner.

| Files | Size | Top left at | Use |
| --- | --- | --- | --- |
| `bell-post` | 46 x 28 | pivot (-17, -23) | outdoors: post and arm |
| `bell-post-down` | 7 x 16 | pivot (+20, +5) | repeats down to the foot of the picture, behind the track |
| `bell-beam` | 46 x 14 | pivot (-23, -26) | inside: a beam on iron rods |
| `bell-beam-up` | 46 x 16 | pivot (-23, -42) | repeats up to the top of the picture |
| `pie-crag` | 46 x 40 | pie (-23, -12) | outdoors: a tooth of rock, the ledge in front of it |
| `pie-crag-down` | 46 x 32 | pie (-23, +28) | repeats down |
| `pie-crag-day`, `-gold`, `-dusk` | 46 x 40 | as `pie-crag` | the Last Mile's three lights, faded like the `mile-` pictures |
| `pie-crag-down-day`, `-gold`, `-dusk` | 46 x 32 | as `pie-crag-down` | the same |
| `pie-nook` | 46 x 52 | pie (-23, -34) | inside: a pillar with a small square lit window, the ledge is its sill |
| `pie-nook-down` | 46 x 16 | pie (-23, +18) | repeats down |

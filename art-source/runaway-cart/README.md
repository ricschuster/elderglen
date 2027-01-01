# Runaway Cart art (note 171)

The goat and its mine cart for the second lantern box. Drawn on the shared palette, not wired
into the game yet. The PNGs in `play/` are the source: `seed.py` made the drafts (frozen) and
`hand.py` is the hand pass over them. Both refuse to overwrite a picture without `--force`.

Review pictures: `python3 art-source/runaway-cart/review.py` writes `cart-goat-sheet.png` and
`cart-goat-moves.gif` to `art-source/build/review/`.

## The anchor

Every picture except the wheel is a 64 x 56 frame with one shared anchor, **(32, 52)**: the cart's
bottom centre on the rail (the first row below the picture). Draw them all at the same spot and
swap them freely. Tilt and squash about the anchor, with goat, cart and wheels together.

Draw order: `cart-back`, goat, `cart-front`, the two wheels.

## Pictures (`play/`)

| Files | Frame | Order, duration |
| --- | --- | --- |
| `cart-back`, `cart-front` | 64 x 56 | still; the tub is 32 wide, its rim 19 above the rail |
| `wheel-0` to `-3` | 11 x 11 | loop while rolling, one step per 2 pixels of road; backwards is 3 to 0 |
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

The wheel's anchor is its centre pixel, (5, 5). In the cart's frame the wheels' centres are at
(24, 46) and (40, 46), so their top left corners are at (19, 41) and (35, 41).

Without the cart (tumble, look, hay) the anchor is the ground under the goat. The hay itself is
not in `goat-hay-0`: draw it in front of the lowered head.

## The track and the things on it (`things/`)

Made the same way: `things_seed.py` drew the drafts (frozen), `things_hand.py` is the hand pass,
`things_kit.py` holds the shared helpers. The PNGs are the source and both scripts refuse to
overwrite them without `--force`. `python3 art-source/runaway-cart/things_review.py` writes
`cart-things-sheet.png` and `cart-things-scene.png` to `art-source/build/review/`; its `Scene` class
shows how every picture is placed.

Anchors are pixel columns and rows in the picture, counted from 0 at the top left. "The line" is the
rail's y: the first row below the cart. All light comes from the upper left, so never mirror a picture.

### Track

| Files | Size | Anchor | Use |
| --- | --- | --- | --- |
| `rail`, `rail-bell` | 16 x 4 | row 0 on the line | a strip, repeats along x; the bell track's is golden |
| `sleeper-*` | 11 x 7 | (5, 0) on the line | `down-2`, `down-1`, `level`, `up-1`, `up-2`, one every 11 pixels |
| `plank-*` | 11 x 7 | (5, 0) on the line | the same five, paler, for hanging track |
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

| Files | Size | Anchor | Use |
| --- | --- | --- | --- |
| `chain` | 6 x 12 | (3, 0) | repeats upwards from the hook to the top of the picture |
| `chain-hook` | 10 x 12 | (5, 10) on the line at the piece's end | |
| `chain-snap-0`, `-1` | 17 x 20 | (8, 10) on the chain, above the hook | once, 80 ms and 120 ms; then no chain |

### Water wheel

The rim stands still and only the spokes, clasps and buckets go round, so the light stays right and
nothing shimmers. Draw order: spokes, rim, small buckets, clasps, arm, hub, `bucket-big-back`, goat and
cart, `bucket-big-front`, then water and splash.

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
| `signal-passed` | 33 x 52 | the same | still, green lamp, arm up |
| `carrot-0`, `-1` | 11 x 18 | (5, 9) on its place | loop, 350 ms each |
| `carrot-pop-0` to `-2` | 23 x 15 | (11, 7) on its place | once, 60 ms each |
| `pie` | 24 x 12 | (12, 5) on its place | still |
| `pie-ledge` | 30 x 12 | (15, -6): 6 below the pie's place | still, stays when the pie is gone; draw it first |
| `pie-steam-0` to `-2` | 14 x 7 | (7, 13): above the pie's place | loop, 250 ms each, half clear |
| `pie-pop-0` to `-2` | 31 x 17 | (15, 8) on its place | once, 80 ms each |

The signal post and the wagon stand on the line: their last row is the one just above it.

### Dust, sparks, the hay wagon

| Files | Size | Anchor | Order, duration |
| --- | --- | --- | --- |
| `dust-0` to `-2` | 21 x 12 | (10, 11) on the row above the line | once, 80 ms each |
| `spark-0`, `-1` | 7 x 7 | (3, 3) | once, 60 ms each |
| `star-0`, `-1` | 13 x 13 | (6, 6) | a smooth landing: 0 for 120 ms, 1 for 80 ms |
| `hay-wagon-back`, `-front` | 96 x 62 | (48, 62): ground centre on the line | still; the goat goes between them |
| `straw-0` to `-2` | 49 x 32 | (24, 31) | once, 90 ms each, from the wagon's (74, 22) |

In the wagon the goat's anchor, (32, 52) in its own frame, goes on the wagon's pixel (44, 43). The front
heap then hides the muzzle of `goat-hay-0`.

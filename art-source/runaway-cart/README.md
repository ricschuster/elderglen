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

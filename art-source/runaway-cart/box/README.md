# The pictures around The Runaway Cart (note 171)

The cabinet, its item icon, the icons of the top bar and the title's name board. Drawn on the shared
palette. The cabinet and its icon are in the game (`art/cartbox/`, from
`scripts/art/export_lantern.py`, drawn by `src/scenes/box-art.ts`). The PNGs here are the source: `box_seed.py` made the drafts
(frozen) and `box_hand.py` is the hand pass over them. Both refuse to overwrite a picture without
`--force`; `box_kit.py` holds the shared helpers.

Review picture: `python3 art-source/runaway-cart/box/box_review.py` writes `cart-box.png` to
`art-source/build/review/`.

Anchors are pixel columns and rows counted from 0 at the top left, on the first row below the picture
where it stands on something. Light comes from the upper left: never mirror a picture.

## Cabinet

| Files | Size | Order, duration | Anchor |
| --- | --- | --- | --- |
| `cart-box-0` to `-5` | 32 x 48 | loop 0 to 5, 180 ms each | (16, 48); footprint 2 x 1 tiles |
| `icon-cart-box` | 16 x 16 | still | the usual item icon |

Size, frames, timing and foot are those of the first box (`art-source/lantern-box/`), and so are the
pillars and the brass gear: the maker is the same. Its own are the walnut and blued steel, the
wheel on a piece of track and the daylight behind the glass. The glass is 17 x 13 at (7, 21), its middle
21 above the foot, so a glow can sit where the first box has its own; make it pale blue, not amber. The goat eats a carrot between frames 1 and 2.
The four spokes make a quarter turn clockwise over the six frames, in six steps of their own, so the wheel glides.
That was drawn into the PNGs later; the scripts would bring the old wheel back.

`scripts/art/export_lantern.py` recolours both cabinets with the `home` palette variant, so the wood
and the outlines of the two match in the inn. Export the top bar icons and the sign on the shared palette:
`home` would turn the orange of the carrot grey.

## Top bar

For the bar of 18 rows at the top of the 384 x 216 picture.

| Files | Size | Use | Place in the bar |
| --- | --- | --- | --- |
| `icon-life` | 13 x 14 | lives, before the number | top left at row 2 |
| `icon-carrot` | 9 x 13 | carrots, before the number | top left at row 2 |
| `icon-pie` | 15 x 9 | a pie caught | top left at row 5 |
| `icon-pie-empty` | 15 x 9 | a pie not yet caught, the same place | top left at row 5 |
| `mark-cart` | 11 x 12 | the cart on the progress line | anchor (5, 12) on the line |
| `mark-post` | 7 x 12 | a signal post ahead | anchor (3, 12) on the line |
| `mark-post-lit` | 9 x 12 | a post passed | anchor (4, 12) on the line |
| `mark-finish` | 11 x 12 | the end of the ride | anchor (1, 12) on the line |

All are still. The marks stand on the line, so draw it low in the bar: two rows, at 14 and 15. Draw the
posts and the flag first and the cart over them.

## Name board

| File | Size | Use |
| --- | --- | --- |
| `sign` | 200 x 54 | the title picture; the rail's top is row 46, its ends are at columns 0 and 199 |

The goat, its cart and the wheels are the finished pictures of `play/` at their own size
(`goat-eat-0`), with the cart's anchor at (21, 46).

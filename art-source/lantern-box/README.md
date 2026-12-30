# Lantern box art (note 157)

The dwarf made arcade cabinet and the shadow play on its screen. Drawn on the shared palette,
not wired into the game yet. The PNGs are the source: `seed.py` made the drafts (frozen) and
`hand.py` is the shape pass (it rebuilds the pictures from the drafts in git).

Review pictures: `python3 art-source/lantern-box/review.py` (with `BASE_URL` set to a served
game it also writes the inn picture, through `inn-shot.mjs`). `look.py` is a working view.

Anchors are pixel positions in the frame, x from the left and y from the top, on the point
that sits on the game position (for feet and bases: the first row below the picture).

## Cabinet

| Files | Frame | Order, duration | Anchor |
| --- | --- | --- | --- |
| `lantern-box-0` to `-5` | 32 x 48 | loop 0 to 5, 180 ms each | (16, 48); footprint 2 x 1 tiles |
| `icon-lantern-box` | 16 x 16 | still | the usual item icon |

## Shadow play (`play/`)

One ink (`void 0`) and the flame's light; the hero's far leg is one step lighter (`timber 1`)
so the run reads. Sizes follow the prototype: tile 14, hero 20 high.

| Files | Frame | Order, duration | Anchor |
| --- | --- | --- | --- |
| `hero-run-0` to `-5` | 24 x 24 | loop, 80 ms each | feet (9, 24) |
| `hero-rise`, `hero-fall`, `hero-land` | 24 x 24 | still; land for about 100 ms | feet (9, 24) |
| `hero-idle-0`, `-1` | 24 x 24 | loop, 500 ms each | feet (9, 24) |
| `hero-out` | 24 x 24 | still (flame gone out) | feet (9, 24) |
| `lamp-unlit`, `lamp-catch-0` to `-2`, `lamp-lit` | 24 x 48 | catch 0 to 2 once, 150 ms each, then lit | foot (12, 48) |
| `oil-flask` | 12 x 12 | still (bob it in code) | centre (6, 6) |
| `moth-0` to `-2` | 16 x 14 | 0, 1, 2, 1, 80 ms each | centre (8, 7) |
| `moth-caught`, `moth-empty` | 16 x 14 | still, the counter: filled and outline | top left |
| `flame-icon` | 9 x 12 | still, lives | top left |
| `stone-0` to `-2` | 12 x 10 | three shapes | base (6, 10) |
| `tuft-0` to `-2` | 14 x 5 | pick by tile | top left, 4 above the ground line |
| `crumble-0` to `-2` | 14 x 12 | whole, cracked, falling | top left at the slab's top |
| `board-left`, `-mid`, `-right` | 14 x 12 | left, mid, mid, right make the 56 wide raft | top left at the deck |
| `water-0` to `-2` | 14 x 8 | loop, 200 ms each; tiles side by side | top left at the surface, 6 below the raft's deck |
| `flag-right-0` to `-2` | 20 x 48 | loop, 130 ms each | pole foot (3, 48) |
| `flag-left-0` to `-2` | 20 x 48 | loop, 130 ms each | pole foot (17, 48) |
| `far-*` | various | still | base centre |

Far silhouettes, drawn at about 35 percent alpha over the far hills:

| Part | Pictures |
| --- | --- |
| Low road | `far-tree` 40 x 56, `far-milestone` 16 x 24 |
| Old stones | `far-stones` 40 x 40, `far-arch` 48 x 48 |
| Windy ridge | `far-pine` 40 x 40, `far-cairn` 20 x 24 |
| High road | `far-tower` 24 x 64, `far-bridge` 64 x 32 |

The water is drawn at about 45 percent alpha, before the raft, which darkens whatever backdrop is
behind it; fill on down from the strip with `void 0` at the same alpha.

The soft glow round the hero's lantern, a lit lamp and a moth is not in the pictures: draw it
in code as a see through disc, as the prototype does.

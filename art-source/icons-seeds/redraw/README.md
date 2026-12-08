# Seeds sheet redraw scripts (note 115, IR10)

- `draw_seeds.py`: the IR10 seed packet (a role map on the `cream` ramp, written to
  `art-source/crops/packet-ir10.png`) and the 12 other seeds on the IR5 shape kit
  (`art-source/icons-fish-goods/redraw/draw_goods.py`) plus a few hand touches. Shared forms: one
  fruit sapling (a two pixel whip, four leaves and one fruit in that fruit's colour on a burlap
  root ball) for the six fruit trees; the good tea sapling puts a bushy glossy sprig on the same
  root ball. With `--write` it writes the packet, `art-source/icons-seeds/icon-<key>.png` and
  pastes the 12 cells into `art/items/items-seeds.png` in place.
- `review_ir10.py`: every cell of the sheet before (origin/main, or `--ref=<commit>`) and after
  at 3x, then all 39 at 1x, into `art-source/build/review/ir10-seeds-3x.png`.
- The 27 crop packets come from `seed_packets()` in `scripts/art/export_glimpse.py`
  (`npm run art:export`): it reads `packet-ir10.png` (`PACKET_PNG`), paints the band on rows 4
  and 5 (front face x 1 to 11, the side face one step darker) and pastes the 7 by 7 mini at
  x 3, y 7. The C6 `packet.png` and its frozen `packet-seed.py` are no longer read; never run
  the seed.
- `items-seeds.json` is never changed; restore any formatting-only change to it.

# Fish icon redraw scripts (note 115, IR4)

- `fishkit.py`: the shared fish kit for both halves of the set (IR4a, IR4b). Imports
  `art-source/icons-materials/redraw/iconmap.py` for the palette. Body presets: `TORPEDO`,
  `DEEP`, `EEL` (bent), `WHISKERED` (flat broad head), `GAR` (with a beak), `RAY` (seen from
  above), `SQUID`; tails `fork`, `lunate`, `fan`, `round`, `veil`, `heter`; named fins; markings
  (`spots`, `stripe`, `bars`, `scales`, `chevrons`, `speckle`, `plates`); eye kinds `small`,
  `big`, `glow`; whiskers; `stamp()` for small upright pixel pieces (a crown); `sparkles()` for
  legend glints.
- Pose rule: the fish lies on the diagonal, tail at the bottom left, head at the top right, back
  to the top left (toward the light), belly to the bottom right. A ray lies snout up (seen from
  above), its tail down. Every fish is scaled to fill 15 pixels (the spec's `size`), whiskers
  and glints left out of the fit.
- Light: a back ramp (back band, lit upper flank, a shine streak behind the head) and a belly
  ramp (pale lower flank, shadowed belly edge). Outlines are the darkest step of each part's own
  ramp; a front part draws a dark line where it meets a part behind.
- `maps_fish.py`: the IR4a specs (`arctic-char` to `hermit-trout`), one dict per fish.
  `draw_fish.py` builds them; it writes `art-source/icons-fish/icon-fish-<name>.png` only with
  `--write` (`--only=a,b` for some).
- `review_ir4a.py`: before (origin/main, or a commit given) and after at 3x, and the after icons
  at 1x and 2x, into `art-source/build/review/ir4a-fish-3x.png`.
- The old `fish-seed.py` is frozen (it exits at once); never run it.
- Repack only the fish cells with `fish_icons()` in `scripts/art/export_glimpse.py` (import it
  and call only that function); restore any formatting-only change to `items-fish.json`.

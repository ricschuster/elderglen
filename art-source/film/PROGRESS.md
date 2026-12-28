# The Twelfth Lamp: where each shot stands (2026-12-28)

Goal: the whole film, every shot painted and reviewed, at least 80% polished, 90% if reachable. No stops for the owner before
that. How to paint: `PAINTING.md`. Story and rules: `docs/design/151_story_film.md`. The film code is `sketch.py`.

| Shot | State |
| --- | --- |
| doorsill, lamps-west, lamps-fail, lamps-return | Painted, reviewed, fixed, in the film |
| kitchen, empty-road, last-lamp | Painted, reviewed, fixed, in the film |
| goodbye, bridge-down, bridge-back | Painted, reviewed, fixed, in the film |
| road-lit (Highsill, then the land) | Painted, reviewed, fixed, in the film |
| four-shares, extra-plate | Painted, reviewed, fixed, in the film; the fixes not reviewed again |
| back-door (with plates), notches, evenglade, supper | Painted, in the film, not reviewed |
| arrival, farm-year, hall-mended | Painted, in the film, not reviewed |
| first-out | Doorstep part done. The hands with the cold lamp are being painted |
| forgotten (map), title and credits | Painted, in the film, not reviewed |
| three-shares (3 panels) | Painted, in the film, not reviewed |
| crossroads, gates | Being painted |
| the-war, house-twelve | Being painted |

## Left for the end

- The straight edges in the bridge bank and the heath were looked at again: ragged enough, not visible at normal size. Left.
- `cut.py draft` renders at 12 frames a second in about 20 s; `cut.py` is the final cut at 24. Sound plan and credits are in.
- Fresh viewer test, honest rating, session handoff, pull request with auto-merge.
- At most three agents at a time. Commit named files only, never `git commit -a`: agents' half done work gets swept in.

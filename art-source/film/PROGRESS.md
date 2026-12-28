# The Twelfth Lamp: where each shot stands (2026-12-28)

Goal: the whole film, every shot painted and reviewed, at least 80% polished, 90% if reachable. No stops for the owner before
that. How to paint: `PAINTING.md`. Story and rules: `docs/design/151_story_film.md`. The film code is `sketch.py`.

| Shot | State |
| --- | --- |
| doorsill, lamps-west, lamps-fail, lamps-return | Painted, reviewed, fixed, in the film |
| kitchen, empty-road, last-lamp | Painted, reviewed, fixed, in the film |
| goodbye, bridge-down, bridge-back | Painted, reviewed, fixed, in the film |
| road-lit (Highsill, then the land) | Painted, reviewed, fixed, in the film |
| four-shares, extra-plate | In the film, reviewed. The painter is on the fix round; new strips must be wired in |
| back-door (with plates), notches | Painted and committed. Not wired into `sketch.py`, not reviewed. Positions in the json files |
| evenglade, supper | Being painted |
| arrival, farm-year, hall-mended | Being painted |
| first-out | Doorstep part done. The dwarf's hands with the cold lamp are still a sketch |
| forgotten (map) | Sketch |
| three-shares (3 panels), crossroads | Sketch |
| the-war, house-twelve | Sketch |
| gates, title | Sketch |

## Left for the end

- Bridge scenery, all three lights: straight vertical edge on the right bank at x 571, y 312-345.
- Wide land: straight edge in the heath below house 3, about x 590, y 346-358.
- Final cut at 24 frames a second (now 12), full HD, sound effects (knock, plates, stones, fire), music, credits.
- Fresh viewer test, honest rating, session handoff, pull request with auto-merge.
- At most three agents at a time. Commit named files only, never `git commit -a`: agents' half done work gets swept in.

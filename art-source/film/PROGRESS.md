# The Twelfth Lamp: where each shot stands (2026-12-28)

Goal: the whole film, every shot painted and reviewed, at least 80% polished, 90% if reachable. No stops for the owner before
that. How to paint: `PAINTING.md`. Story and rules: `docs/design/151_story_film.md`. The film code is `sketch.py`.

| Shot | State |
| --- | --- |
| doorsill, lamps-west, lamps-fail, lamps-return | Painted, reviewed, fixed, in the film |
| kitchen, empty-road, last-lamp | Painted, reviewed, fixed, in the film. Last-lamp reviewed again (87), sleeve and taper light fixed |
| goodbye, bridge-down, bridge-back | Painted, reviewed, fixed, in the film |
| road-lit (Highsill, then the land) | Reviewed again: FIX (82). City gate being repainted to match the gates shot; fade shortened |
| four-shares, extra-plate | Reviewed twice; highlight and shadow fixed in the film code |
| back-door (with plates), notches | Reviewed: FIX (84), SHIP (90). Door, plate stack, wall lamp, last notch being fixed |
| evenglade, supper | Reviewed: SHIP (86), FIX (80). Oriel's hands being repainted |
| arrival, farm-year, hall-mended | Reviewed: FIX (86, 82, 78). Farmer's head and arm, winter fence, old window, sky lines being fixed |
| first-out | Reviewed: SHIP (87); smoke, thumbs and lids being fixed |
| forgotten (map), title and credits | Reviewed: SHIP (92, 90); small niceties done |
| three-shares (3 panels) | Reviewed: SHIP (88) |
| crossroads, gates | Reviewed: FIX (82, 82). Farmer to walk in, far poles to go |
| the-war, house-twelve | Painted, in the film. A soldier who looked like a child is being repainted; then review |

## Left for the end

- The straight edges in the bridge bank and the heath were looked at again: ragged enough, not visible at normal size. Left.
- `cut.py draft` renders at 12 frames a second in about 20 s; `cut.py` is the final cut at 24. Sound plan and credits are in.
- Fresh viewer test, honest rating, session handoff, pull request with auto-merge.
- At most three agents at a time. Commit named files only, never `git commit -a`: agents' half done work gets swept in.

## In work when this was written (three painters)

1. The war and house twelve: young soldier made a clear adult, lookout's elbows, Aldreth in her middle forties, coats varied, one more head cell.
2. After the first review: arrival arm (timed cells), farm year (winter head, hoe, fence overlay `farm-year-fence.png`), hall (old window, farmer's head and arm,
   sky lines), back door (`back-door-opening.png`, 3 hard cuts of about 0.12 s; wall lamp; plate stack in steps of 2 plates), notches (`notches-newest.png`),
   first-out (smoke, thumbs, lids). The new strips and timed key lists must then be wired into `sketch.py`.
3. After the second review: gates (no bare poles, smoother leaves), Highsill's city gate to match the gates shot, crossroads (farmer walks in), supper (Oriel's hands,
   dish cells), then the boulder in the horse panel and the elves' necks in Evenglade.

Then: wire in, check sheets, commit; review the war and house twelve and every fix; `cut.py` at 24 frames in the background; look through frames of the film file;
fresh viewer test; honest rating; send the film; handoff and pull request. Whole draft last rendered at 4 min 16 s (checked with ffprobe; an earlier note of 4 min 20 s was wrong, that render had crashed in house twelve).

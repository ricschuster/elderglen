# Painting a shot of The Twelfth Lamp

Read this first, then the shot's row and the rules in `docs/design/151_story_film.md`.

## The bar

- `art-source/film/pictures/doorsill.png` and `doorsill-lit.png` set the quality and resolution (owner, 2026-12-28). View both before drawing.
- One picture pixel is three screen pixels. Paint at 640x360, or larger if the camera drifts. Nothing is ever enlarged, and no
  close-up is cut out of a wide picture.
- Placeholders in `art-source/film/sketch.py` show the rough layout only. Improve on them.

## Method

- One script per shot, `art-source/film/paint_<shot>.py`, with every pixel in the script. Method as in `paint_doorsill.py`: a
  material and a step on its ramp first, then light. Reuse the helpers in `art-source/title/title_common.py`.
- Outputs go to `art-source/film/pictures/<shot>*.png`, with positions in `art-source/film/pictures/<shot>.json`. The script refuses to overwrite without `--force`.
- Moving parts are separate strips of equal cells with a paste position. Pasted in place they match without a seam.
- Order: big shapes, light, detail, then a shape pass in crops at 4x to 6x.

## Faults that reviews found

- Light that ends in ruler-straight steps, round blobs or loose patches. It must fall off along grain, courses and folds.
- Cast shadows brighter or colder than the lit surface around them.
- The same mountain, tree or house stamped several times. Speckle. Stray pixels.
- Things in rows: lamps are never in a row, and crowds and houses should not be either.

## People

- Natural proportions, simple faces, clear outlines, folds in clusters. `art-source/film/pictures/kitchen.png` sets the look.
- Brimmers are the small folk of the valley: about waist to chest height on a human, broad brimmed hats, bare or simply shod feet.
  Look at `art/people/halfling-*` for the game's own look. Dwarves are broad and bearded, elves tall and slim.
- The farmer's face is never seen. The villain is never shown, named or hinted at. No fighting. Nobody dies.
- No readable writing in letters. Chalk numerals on the bridge stones are the one exception.
- Own designs only. Nothing that copies another work's characters, places or cities.

## Working

- Helper scripts and scratch files go in a scratch folder named after your shot, never loose in a shared one.
- Touch only your shot's files. Others paint at the same time. No commits, no browsers, small single-process runs.
- Review sheets go to `art-source/build/film/review/<shot>-*.png`: the picture at 2x, the hard parts at 5x, and a 320x180 crop
  beside the doorstep at 3x.

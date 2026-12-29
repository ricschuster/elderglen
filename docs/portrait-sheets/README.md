# Portrait sheets

One sheet a person, in words only, to draw their portrait from (note 15, decision 1). The owner draws from it in pencil, and
Claude draws the first version from the same sheet.

- **No pictures.** Claude's portraits and the game's figures are never put in a sheet, and no sheet says what Claude drew, so
  that the pencil drawing starts fresh.
- **Fixed** is what the game already shows or the story says; the portrait must agree with it. **Open** is the artist's.
- When a pencil drawing comes in, it takes the place of Claude's version.
- **To draw from, use the PDF:** `node scripts/portraits/sheets.mjs` prints every sheet as one Letter page with a blank square
  to `art-source/build/portrait-sheets/` (git-ignored). The text here is its source.
  It is made for a black and white printer: name every colour in words; the script prints each swatch as the grey to shade at.

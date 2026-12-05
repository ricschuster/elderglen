# 124. UI art

Status: settled 2026-12-05 (rulings 1 to 4 by the owner; 5 to 12 Claude's, art and code
calls). FOCUS NOW item 4 (`docs/handoffs/PRIORITIES.md`): the toolbar, the pack and menus,
the dialogue box and the frame. Builds on notes 64 (window, HUD anchoring, UI size), 102
(HUD pass, Social page), 115 (sheet pipeline) and 117 (art direction). No rule, number or
map changes.

## Today

Every screen is a flat dark green rectangle (`0x10201a`) in a thin painted wood rim
(`paintUiFrame`, `src/scenes/art.ts`, a 24 by 24 nine slice). Buttons are rust rectangles
with a white stroke, slots are dark boxes, and all text is the browser's monospace font at
18 to 30 px. There is no shared kit: 44 scenes draw their own rectangles and text styles.
Villager lines appear only as the HUD message line at the top left; there is no dialogue
box. The Social page and the witch test draw a crude portrait (the sprite's head, scaled,
`src/scenes/portrait.ts`).

## Rulings (owner, 2026-12-05)

1. **Oak and linen.** Panels are a weathered oak frame with bronze corner studs and small
   interlace or leaf scroll corners (note 117, P8), around a warm undyed linen panel with
   dark text. Light and easy to read. Stardew, from memory, uses a wooden frame around a
   parchment panel (SC-236); ours is our own materials and ornament.
2. **An open licence pixel font** (OFL, CC0 or CC BY), wide Latin coverage, crisp at whole
   number scales. Every screen switches at once. Our own font can come later for signs and
   titles (P8).
3. **A dialogue box with a portrait (Stardew, from memory, SC-237).** A large box across
   the bottom, the text typing out, a portrait and name plate on the right, click or tap to
   go on. Until portraits are their own art item, the portrait is today's sprite crop.
4. **A shared kit, all screens.** The pieces are drawn once, a small UI kit draws them, and
   all screens move onto it so the game changes together. Layouts stay as they are.

## Art and code calls (Claude, 2026-12-05)

- **5. The pieces** (one sheet, `art/ui/ui.png`, through the note 115 pipeline, the
  `ui-frame` key replaced):

  | Piece | States |
  | --- | --- |
  | Panel (nine slice: oak frame, linen fill) | one |
  | Inset (nine slice: a sunken linen well for lists and text) | one |
  | Slot | empty, selected, hover |
  | Button (nine slice) | normal, pressed, disabled; a rust "danger" tint for Trash and Exit |
  | Tab | on, off |
  | Close (X) | normal, pressed |
  | Tooltip and hint box (small nine slice, thinner frame) | one |
  | Name plate | one |
  | Dialogue box (panel plus portrait well) | one |
  | Clock panel (date, time, a sun and moon dial, gold) | one |
  | Energy bar (frame, fill, low fill) | three |
  | Hearts, gift and talk boxes (Social page) | full, empty, greyed; ticked, open |

- **6. Pixel scale.** UI art is drawn small and shown at whole number multiples: 4 HUD units
  per art pixel in the big layout (a 64 unit slot is a 16 pixel slot), 3 in the small one.
  Item icons sit on slots at the same scale as the slot. If the small layout's 44 unit slot
  does not divide, it moves to 48 (note 27's touch target still holds). The UI size setting
  (note 64) scales the lot; between whole steps the canvas filters nearest.
- **7. Colours.** All UI colours come from the shared palette's core ramps (note 117):
  oak from the wood ramp, linen from the cloth ramp, bronze studs, ink text near the
  darkest step, a muted rust for danger, a sage for "on" states. The kit exports named
  colours (`ink`, `inkSoft`, `gold`, `danger`, `good`), and scenes stop writing hex.
- **8. Text styles.** The kit has four styles on the one font: `title`, `body`, `small` and
  `number` (for stack counts and gold), sized to whole multiples of the font's design size.
  Text on the dark world (HUD hints, floating numbers) keeps a light ink with a one pixel
  dark outline.
- **9. The font.** The package tries two or three candidates (for example Pixel Operator,
  CC0; monogram, CC0; Silver, CC BY 4.0) in the pack, a shop list and the dialogue box,
  and picks the most readable at 960 by 540 and on a tablet. The font file and its licence
  go in `public/fonts/`, the credit in the credits list beside the audio ledger.
- **10. The dialogue box.** It is a scene over the world, not part of the HUD. Lines split
  into pages that fit the box (a pure function in `src/core/`, tested); text types out at
  a steady rate; a click, tap or the use key first finishes the page, then goes on; the
  last page closes it. The portrait well is on the right with the name plate under it.
  Villager talk, gifts, shrine notes and other spoken lines go to the box; system notices
  (a full pack, a saved game) stay on the HUD message line. The player keeps still while
  it is open, as with any menu.
- **11. The HUD.** The toolbar becomes slots on a panel strip; the clock panel and the
  energy bar get their drawn pieces; the hint panel becomes a tooltip box. Positions stay
  where note 64 anchors them.
- **12. Every generated picture gets a shape pass** (`docs/agent-workflow.md`) before the
  owner's look.

## Build packages

One item a package (note on token budget). Each package ends with a review image in
`art-source/build/review/`.

1. **U1 Font and text styles.** Try the candidates, pick one, add the kit's text styles
   and colours (`src/scenes/ui-kit.ts`), switch every scene's text to them.
2. **U2 The pieces.** Draw the sheet (call 5), shape pass, export through the pipeline.
3. **U3 The kit and the frame.** Panel, inset, slot, button, tab, close and tooltip
   functions in the kit; `frame()`, the menu tab bar, the pack and the HUD move onto it.
4. **U4 The other screens.** The remaining scenes move onto the kit (two packages if
   large); screens stop drawing their own rectangles and hex colours.
5. **U5 The dialogue box.** The paging function, the scene, typing, the portrait and name
   plate; spoken lines routed to it.

Then the full checks and a playtest once for the pull request.

## Later

Real portraits (note 15, SC-228) are their own art item; the box takes them when they come.
Our own pixel font for signs and titles (P8). Screen layouts (note 49) are not redrawn here.

## Built

U1 built 2026-12-05: font Jersey 10 (OFL, `public/fonts/`), chosen over VT323 (too thin and
narrow, close to the old monospace) and Pixelify Sans (soft, uneven pixels, hard to read small);
it is crisp, bold and narrower than Courier, so layouts hold at 20 px. Styles in
`src/scenes/ui-kit.ts` on a 10 px grid: `small` 10 (old sizes up to 12), `body` 20 (13 to 22),
`title` 30 (23 to 38), `number` 20, one-offs `fontPx(n)` (44 is 40, 96 is 100); `textAt(px)`
serves the three dynamic sizes. The font loads in `src/main.ts` before the game starts and falls
back to monospace. Credit: `public/fonts/CREDITS.md` (the audio ledger is a sounds-only JSON, so
there was no general list; the Options credits row can read this file later). Left: 12 px chips
(creator options, slot labels) are now 10 px and small at 960 by 540; the Skills paragraph and a
few 13 px lines may crowd their footers (the pack footer was set to `small`); `number` is not yet
applied to stack counts and gold; the throwaway witch test scene keeps its own size.

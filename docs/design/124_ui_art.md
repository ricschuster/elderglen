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

1. **Oak, vellum and knotwork** (changed 2026-12-05 from oak and linen; the owner asked for a
   Lord of the Rings leaning look). Panels are an old book bound in wood: an oak frame with a
   thin knotwork band round every edge, gold leaf corner bosses, an aged vellum fill that
   darkens towards the edges, dark ink text; the dialogue box has an illuminated initial. We
   draw on Tolkien's own sources (insular manuscripts, knotwork, runes), never the films' or
   books' lettering, fan fonts or art. Stardew, from memory, uses a wooden frame around a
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
  | Panel (nine slice: oak frame, vellum fill) | one |
  | Inset (nine slice: a sunken vellum well for lists and text) | one |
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
  oak from the wood ramp, vellum from cream and wool, gold leaf bosses, ink text near the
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
  Villager talk, gifts, shrine notes and other spoken lines go to the box. The player keeps still while
  it is open, as with any menu. Since note 146 G7 the HUD message line is gone: what stops you or is to be
  read (shut doors, signs, letters) also opens the box, and small news (item gains, eating, quick notes)
  slides in at the bottom left with an icon (`src/core/messages.ts`).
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
A lettering revisit (owner, 2026-12-05: keep Jersey 10 for now): an uncial or insular
manuscript lettering for titles, name plates and signs, open licence first, our own later (P8). Screen layouts (note 49) are not redrawn here.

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

U2 built 2026-12-05 (structure pass). Owner change to ruling 1 the same day, applied here (the
coordinator updates the ruling text): panels look like an old book bound in wood, drawn from
insular manuscripts in our own way: an oak frame with a thin carved knotwork band round every
edge, gold leaf corner bosses, and an aged vellum fill (warm cream, darker in a band just inside
the frame, the middle flat so it tiles); the dialogue box has gilded knotwork, bosses with red
centres and an illuminated initial. Files: `art-source/ui/ui-seed.py` (writes
`art-source/ui/<key>.png`, refuses to overwrite without `--force`, frozen after the shape pass),
`art-source/ui/ui-review.py` (`build/review/ui-u2-pieces-8x.png`, every piece at 8x with its key,
and `ui-u2-mock-4x.png`, a 240 by 135 mock screen at 4x with Jersey 10 text), the `UI` table and
`ui_art()` in `scripts/art/export_glimpse.py` (writes `art/ui/ui.png` and `ui.json` on the `home`
palette; 32 by 32 cells, each piece at its cell's top left with its size in `sizes`, the nine
slice borders in `slices` as [left, right, top, bottom]); `px check-all` now covers
`art-source/ui/`. Keys and borders: `ui-panel` and `ui-dialogue` 32 by 32, border 10;
`ui-inset` 12 by 12, 3; `ui-slot`, `-selected`, `-hover` 16 by 16 (fixed); `ui-button`,
`-pressed`, `-disabled`, `-danger`, `-danger-pressed` 16 by 16, [3, 3, 3, 4]; `ui-tab-on`,
`ui-tab-off` 16 by 16, [4, 4, 4, 2], open at the bottom; `ui-close`, `-pressed` 12 by 12 (fixed);
`ui-tooltip` 12 by 12, 3; `ui-nameplate` 16 by 14, 4; `ui-portrait-well` 16 by 16, 4;
`ui-initial` 14 by 14 (fixed, the letter left blank for code); `ui-clock` 16 by 16, 6; `ui-dial`
16 by 12 (fixed); `ui-energy-frame` 10 by 24, [3, 3, 4, 4], a 4 wide well; `ui-energy-fill`
and `ui-energy-low` 4 by 4 (stretch or tile down the well); `ui-heart-full`, `-empty`, `-grey`
7 by 6; `ui-box-ticked`, `ui-box-open` 7 by 7. No palette entries added. Used: oak on `bark`,
vellum on `cream` (fill step 3, light faces step 4) with `wool` 4 and `limewash` 4 for the aged
band and the sunken wells, gold leaf on `gold`, danger on `roof` (a muted terracotta rust), the
greyed button and heart on `limewash`, the tick on `sage`, energy on `meadow`, low energy on
`amber`, hearts on `fruit`, the dial and the initial's ground on `azure`, the dialogue bosses
and initial dots on `cloth`. Judgement calls: the panel border is 10 (40 units at 4x) to hold
the band and the vellum edge; the knotwork band repeats every 6 pixels and the 32 pixel cell
leaves a 12 pixel middle, so U3 must tile the panel and dialogue edges (a stretched band
smears), every other edge is even along its length and can stretch; selected slots ring in
gold, hovered ones in pale vellum with a lighter well; buttons are raised vellum on an oak rim
with a dark side row, pressed drops a pixel and loses the side. The game's `ui-frame` key and
painter are untouched (U3 replaces them); the loader takes the sheet's unused keys and the
extra `slices` field without complaint. Shape pass U2b follows: first the knotwork band (at 1x
it reads close to a checker; make the over and under crossings read), the panel bosses
(rounder, a knot on the face), the tab on where it joins the panel (its inner lines run into the
frame), then the initial's corner knots and the dial's sun and moon.

U2b built 2026-12-05 (shape pass). The PNGs in `art-source/ui/` are the source; the seed is
frozen (`ui-seed.py` refuses to write, even with `--force`). Per piece: `ui-panel` and
`ui-dialogue` have a new frame profile: outline, a lit oak rim (top and left, darker on the
right and bottom), a 5 row knotwork band, then the dark inner line and the vellum edge as
before. The band is a two strand twist on a carved ground: each strand two pixels deep (a lit
top pixel and a body), the strands cross every 6 pixels, the strand going down to the right
passes over, and the strand passing under breaks with a dark gap on each side of the over
strand. Oak band: strands `bark` 6 and 4 on a `bark` 2 ground; gilded band (dialogue): `gold` 4
and 2 on `bark` 1; gaps `bark` 0. The repeat is now 12 pixels (two crossings), the border
stays 10 and the 12 pixel middle holds exactly one repeat, so U3 tiles the band edges (the
phase starts at pixel 10 of each edge; the side bands are the top band turned, lit on the
left). The corner bosses are round 7 by 7 gold leaf bosses spanning rim to inner line, lit top
left, with a cast shadow down right; the panel's have a small open ring knot round a lit
centre, the dialogue's a red cabochon centre (`cloth`). The bands run straight into the
bosses' sides. `ui-tab-on`: the inner lines turn out into the panel's inner line and the
vellum opens below it; its slices are now [4, 4, 4, 3] (was [4, 4, 4, 2]), and U3 places it so
its last 3 rows land on the panel's rows 7 to 9 (the panel's inner line and vellum edge).
`ui-tab-off`: oak grain in the fill, a carved groove inside a lit rim, gold corner studs.
Buttons: pressed is sunk (one pixel lower, a dark shade row on top and left, a darker face,
`cream` 2, a lit lip bottom and right, no side); danger pressed the same on `roof` (face 3);
disabled is flat and grey (`limewash` 3 face, `limewash` 2 edge, no lit rim). `ui-initial`:
the checker corner knots are now gold spandrels with a red dot, the azure ground sunk (darker
top and left row). `ui-dial`: a clean half ellipse dome, a round sun with four rays on the day
side, a crescent moon and one star on the night side. Hearts, boxes, slots, inset, tooltip,
clock, energy and the other pieces were looked at and left as they were. `ui-review.py`: the
mock's first letter is bright vellum with an ink stroke, centred on the initial, and the name
plate text is centred. Left for a leaf level pass: the twist's long straight runs between
crossings (a curve would read more as a plait), the boss face detail, the initial's spandrels.

U3a built 2026-12-05: the kit and the first three users. `src/scenes/ui-kit.ts` now has the
named colours (`COLOR` for Phaser, `INK` for text): `ink` bark 1, `inkSoft` cream 1, `gold`
gold 1, `danger` amber 1, `good` meadow 1 (all dark enough for vellum), `light` cream 4 and
`outline` bark 0 (for text on the dark world). Pieces, in menu units at 4 units per art pixel:
`panel(scene, x, y, w, h, kind?)` (panel or dialogue), `inset`, `slot(scene, x, y, state)`
(returns `{ hit, set(state) }`, states empty, selected, hover; a pointer over it also shows
hover), `button(scene, x, y, w, h, label, onClick, { danger?, disabled? })` (returns `{ hit,
label, setLabel, setDisabled }`; pressed while down, the click fires on release over it),
`tab(scene, x, y, w, h, label, on)` and `closeButton(scene, x, y, onClick)`. The loader now
keeps each key's `slices` (`artSlice(key)` in `art-sheets.ts`, `slices` checked in
`src/core/artsheets.ts`, test in `tests/artsheets.test.ts`). Panels and dialogue boxes are
canvas textures composed at the needed art size and cached as `key@WxH`: corners, the four
edge strips repeated whole, the flat middle tiled. Where the length does not hold whole 12
pixel repeats, the leftover is clipped equally at both ends (the partial repeat sits next to
each boss, whole repeats between), so on the 240 by 135 panel the partial repeats are 2 and 2 pixels
wide on the top and bottom bands and 3 and 4 tall on the sides. Everything else is a Phaser nine slice at
scale 4. Text styles now carry colour: `body`, `title` and `number` are `ink`, and `small` is
20 px (the same as body) in `inkSoft`, so the difference is colour only and nothing is under
20 px. `frame()` draws `panel()` over the whole box (the panel is the interactive backdrop),
title and money in ink at y 44 and 48 clear of the top border, the message at x 48, and Close
as a kit button at 808, 448 (it was in the border); `paintUiFrame` and the `ui-frame` key are
gone. The menu strip uses `tab()`: the current tab is 0 to 40 tall so its last 3 rows land on
the panel's rows 7 to 9, the others are 4 to 40 and sit lower; hit areas follow those boxes
(a few units smaller than before); the X is `closeButton` at 872, 0. Pack: backpack cells are
`slot()` (the keyboard cursor shows as hover), worn slots `inset()`, buttons `button()` at 96
by 44 (Trash is danger, Projects now 20 px like the rest), stack counts `TEXT.number`, the
hint footer moved up to y 410 (it sat in the bottom border). Left for U3b: the HUD. Left for
U4: every other screen still draws dark rectangles, light text and its own buttons (the
shop, skills, social, tooltip), and some run past the panel's 40 unit border, so the branch
looks mixed until they move; the fixed positions of their titles and message line may want a
look then.

U3b built 2026-12-05: the tab strip fix and the HUD on the kit. Tab strip: hosted pages now
draw their panel from y 16 (`STRIP_H` in `ui-kit.ts`, used by `frame()`), so the strip stands
above it. The on tab is 56 tall (0 to 56, its last 3 art rows on the panel's rows 7 to 9, the
panel's inner line), the off tabs drawn from 4 to 32 with a 36 unit hit area (as before), the
on tab's hit area 56; the X stays at 872, 0 clear of the right boss. `tab()` takes `hitH` and
`textY`. Pack fits unchanged; Skills fits (its footer already ran into the bottom border, a U4
item). HUD: `slot()` takes a unit (HUD units per art pixel) and returns `img`, `move()` and
`setVisible()`; the toolbar slots are kit slots (selected for the held slot) on a light `inset`
strip (alpha 0.85, a 4 unit rim, no taller than slot plus rim), icons at 0.75 of the slot
(12 art pixels), the stack count in `TEXT.number`, light with a 2 px (1 pixel) dark outline,
in the slot's bottom right. `SLOT_SMALL` moved 44 to 48 (a 16 pixel slot does not render
cleanly at 2.75 units per pixel; 3 does); tests updated. Clock panel: `ui-clock` at 240 by
76 (was 176 by 62) with `ui-dial` left of the date and time (ink), the weather and event icons
on the right (still drawn shapes), the gold box an `inset` 44 tall with gold text. Energy and
health: `ui-energy-frame` at 40 by 112 (was 22 by 110: whole art pixels), `ui-energy-fill`
tiled whole pixels tall from the floor, `ui-energy-low` below a third; the E and H tags and
the hover numbers kept (the number now sits in a `ui-tooltip` box). Hint box: `ui-tooltip`
nine slice, ink text; the message line, status note and held name are light with a dark
outline. `Tooltip`: `ui-tooltip` nine slice 236 wide, name and body in ink, the type line in
darker versions of the old colours. Left for U4: the HUD's round and square buttons (Use,
Action, Menu, Craft, Hats, Journal, Row, DBG), the can's water meter, the dial does not turn
with the time, the Skills footer, and the weather and event icons.

U4a built 2026-12-05: the menu tab pages on the kit. Social, Skills, Journal, Orders, Animals,
Special and the placeholder tab page now use `panel`, `inset`, `button` and the ink styles; none
writes a hex colour or draws a dark rectangle. Kit: `icon(scene, x, y, key, unit)` (a picture at
whole units per art pixel) and `UiButton.destroy()` (lists that redraw). `Menu` in `panel.ts`
moved onto the kit too, so every screen that lists rows (Orders, shops, hall, crafting and the
rest) gets it at once: each row is an `inset` with a gold ring on the cursor row, buttons are kit
buttons (width rounded to whole art pixels, height `rowH - 6` rounded down to 4 units), detail
text is `small`. Social: hearts are `ui-heart-full`, `-empty` (up to the cap) and `-grey`
(beyond it), 3 units per art pixel in rows (24 unit stride, 240 wide) and 4 on the detail page;
gift and talk boxes are `ui-box-ticked` and `ui-box-open` at 3; rows are `inset` wells (an unmet
row at 0.6 alpha), the list now sits inside the 40 unit border (x 44, 872 wide, 404 tall, bar at
910), the host's build rule is a kit button, and the detail page is one inset with Back and
Replay as buttons (Back at the right so it does not cover the portrait). Skills: the XP bars
are an inset with a `COLOR.good` fill, rows 60 apart, and the footer paragraph stands in an
inset ending at y 496. Journal: the section tabs are kit buttons at y 44 with a gold ring on
the open one, the body is an inset (y 88 to 440), the hint line wraps at 740 and clears Close.
Orders: the board is at x 48, 864 wide, rows 50, title at y 80 below the frame title, hint at 442;
the intro's button is a kit button. Judgement calls: the portrait boxes in `addPortrait` are
still a dark square with a gold stroke (art, not in this package); the Journal section ring is
a stroked rectangle, not a drawn piece. Left: the dark portrait box, `frame()` unchanged (title
44, money 54 hosted, message 466 all clear of the strip and border), Animals and Special were
only seen empty and by direct launch (their tabs hide until there is content).

U4b built 2026-12-05: the windowed screens on the kit. Chest, Gallery, Mail, Fishing (window and
HUD parts only), Cave choice, Exit, Festival, Shipping, Report, Profession, Bed, Wedding, Shrine,
Summit and End no longer draw dark rectangles, hex colours or homemade buttons. Kit: `portraitWell`
(the `ui-portrait-well` nine slice and the inside square's side), `UiButton.setVisible`; panel.ts:
`fullPanel(scene)` (a whole-window panel that blocks taps, for the small screens that have no
`frame()`). Chest and Gallery grids are `slot()` at 3 units (48 square, touching in the Gallery,
52 pitch in the Chest), the Chest long-press menu is a `tipBox` with kit buttons, the colour
swatches keep their data colours with a gold ring. `addPortrait` draws the well at 2 units per art
pixel in small boxes and 4 in big ones, with the sprite crop fitted inside the frame (Social now
shows it). `Menu` shifts in to x 44 and narrows to stop at 916, so every list screen clears the
border, and the frame message moved to y 460 with hints at 482. Text on these screens is ink on
vellum; highlights use `INK.gold`, `INK.danger`, `COLOR.gold`; the one-hit files in the brief
only had light text colours and were changed to `INK.ink`, `INK.inkSoft` and `INK.gold`.
Judgement calls: the Bin is two `Menu` lists, not a slot grid, so it came with U4a and only its
prompt (a `panel` with kit buttons) and positions changed; Shop, Bin and Market show 6 rows so the
Close button no longer covers the last one; the Shrine and Summit stage shapes (canopy, stone,
table, hats) and the Fishing track, fish and chest are world art and keep their colours; the
Shrine's night look is now a vellum page. Left: Wedding, Shrine, Summit, Festival and the Mail
card were not opened in the browser (only typechecked), Fishing's fight view was not shot.

U4c built 2026-12-05: the HUD buttons, the can meter and the turning dial, plus three layout slips
from the U4b review. Part 1: `Menu` columns start no higher than y 82 (below the frame title) unless
hosted, so header labels clear the title on Chest, Bin, Mailbox and Shop; Chest `TOP` is 80; the Shop
key hint is at y 478, inside the border; the Fishing tip is at y 380 and wraps at 740. HUD: Use,
Action, Menu, Craft, Hats, Journal, Row and DBG are kit `button()`s with ink labels. Use and Action
are square kit buttons at the old circles' diameters (104 and 72, hit area the square), not round:
the kit has no round piece. Menu-type buttons are 92 by 40 (was 90). Kit: `UiButton` gains `face`
and `move()` (the HUD re-anchors them), and `inset()` takes a unit. The can meter is a 14 by 7 pixel
`inset` well at the slot's scale with a `COLOR.good` fill in whole pixels (the old blue is gone).
The dial: rotating the dome would clip and blur, so a one pixel cream hand with an ink edge turns
from its base, one step an hour (20 steps, 6:00 to 2:00). Weather and event icons keep their shapes
with colours from palette ramps (`ICON` in `hudpanel.ts`). Left: the stick tints in `controls.ts`
are still hex (world overlay, not drawn buttons); the weather sun overlaps the date text; the hand
covers some dial art; the small layout was seen at 6:00 only (the time set did not take there).
`controls.mjs` shows two findings (rebound keys) that fail the same way without these changes.

U4d built 2026-12-05: the full-screen scenes. Title, Lobby, Name, Creator, the Heart event's text
box and Placement's side panel now use the kit; the stick tints in `controls.ts` come from `COLOR`
and amber 3. Title, Lobby, Name and Creator stand on `fullPanel` with ink text, kit buttons and
`inset` wells (title cards, the join field, the name field, the creator's row list); Delete and
the creator's keyboard cursor use `danger` and a gold ring. The title had no picture behind it, so
there was no backdrop to keep. Title and Lobby layouts moved inside the 40 unit border (cards 44 to
916 wide, the footer buttons up to y 478, the lobby's panels 412 wide, key grid at a 40 pitch).
Creator: the preview stays a meadow patch (world art) inside an `inset`; the rows share one inset,
row pitch 28 (was 27), label chips are kit buttons 28 tall with a gold ring on the picked one,
colour chips stay data swatches with an ink edge and a gold ring, OK is a kit button that disables.
Heart event: the text box is `panel(..., "dialogue")` across the bottom (70, 340, 820 by 184),
speaker in gold ink and the line in ink, answers are kit buttons; no typing or paging (U5). The
Skip hint, emotes and the stage name tags keep light text with a dark outline (text on the world).
Placement: a `panel` over the side (x 730 to 960) with the title, hint and kit Confirm and Cancel
(Confirm disables when the spot is blocked); the ghost and tile tints are unchanged. Shop fix: the
sell list only shows items the shop can buy (it dropped `tool:axe` and kept items, which `sell`
refuses). Left: the Heart event and Placement were seen on the default farm only, the Lobby's host
column only in its "cannot host" form; the no-camera Heart backdrop rectangle is still stage art.

U5 built 2026-12-05: the dialogue box. `src/core/dialoguepages.ts` has `pages(text, charsPerLine,
linesPerPage)` (word wrap, long words cut, `\n` kept, empty text one empty page) and `typed(page,
elapsedMs, cps)`, tested in `tests/dialoguepages.test.ts`. `DialogueScene.ts` exports `DialogueBox`
(the shared box: `panel(..., "dialogue")` at x 40, y 340, 880 by 184, or y 268, 880 by 256 for a speaker with a portrait, note 15, text in `TEXT.body` ink, the
`ui-initial` with the first letter in gold and two indented lines beside it on page 1, typing at
40 characters a second by the wall clock, the portrait well on the right with the `ui-nameplate`
under it holding the name in light ink) and the `dialogue` scene (launched over the paused farm with
`{ name, text, portrait? }`; click, tap, Enter, Space or E finish the page then go on, the last page
closes, Esc closes; a tap inside the first 200 ms is ignored so the one that opened it does not
turn the page). The line width is measured once from the alphabet at the body style, with 5 percent
spare. Routed: `meet()` in `FarmScene` (talk, gifts, courting gifts, with the heart text and shop
note it already appended, and the lantern note) goes to the box with the villager's portrait; an
empty line stays a HUD notice. The Heart event uses the same `DialogueBox` for speaker lines and the
"You were given" line (the speaker's portrait if a villager; the player gets none), keeping its
choice buttons over the covered box. Lobby: the Join button ran past the inset and panel border
(x 862 to 952); it is now x 822, 84 wide, and the list wrap is 372. Left: spouse, pet, feast,
shrine and ice-hunt lines still use the HUD message line (other paths than `meet()`); the portrait
is still the sprite crop; the initial is the drawn piece with a gold letter laid over it, so a
real illuminated letter set would replace it; the player's heart event lines have no portrait.

D1 built 2026-12-05: two U5 follow-ups. `FarmScene.speakLine(name, text, portrait?)` opens the box
with any speaker (the pet and the shrine have a name only). Moved to the box: patting the pet
(`farm-pet.ts`), the Hollow Eve niche line, the seed hunt offer from Cuthbert, the feast reaction
when no secret giver steps forward, Cuthbert at the ice contest (count, judging and prize text; the
prize sentence now has its space), and the shrine note and statue lines, host and guest. Kept on the
HUD line: the feast reveal line (the walk runs on the live farm scene, which the box would pause),
the festival `say` replies from the host (mostly refusals and problems), the Hat Parade start, the
Dilly arrival lines (a timed scene), and every "you got X" or "too tired" notice. Spouse talk
already went through `meet()`. The page key now comes from `dialogueKeys(bindings)` in
`src/core/bindings.ts` (Enter and Space, plus the Use and Action keys as bound; the fixed E is
gone), tested in `tests/bindings.test.ts`.

- **P1, HUD top right (2026-12-05).** Layout after Stardew's, our own pixels and look: one oak
  frame (`ui-clock`, 300 by 168) with a tall dome dial left (`ui-dial-big`, 26 by 30 art pixels,
  104 by 120 units, sun left, moon and stars right, hand drawn in code from the dome's base
  centre, 10 art pixels long) and three stacked vellum insets right: date ("Wed. 17", new
  `shortDate`), an icon row (weather, season, event) and time. Under it the money bar (`ui-clock`
  at half scale, 300 by 68) with the new `ui-coin` (9 by 9) and the number in 40 px danger red,
  without the old "g" unit. Date and time are 30 px (was 20). `PANEL_W` 300 (was 240),
  `PANEL_BOTTOM` 248 (was 132), so the stacked buttons start lower. Pieces are drawn by
  `art-source/ui/ui-hud-seed.py` (the U2 seed stays frozen) and added to the UI sheet; the shape
  pass is still to come. Contrast, from `art-source/ui/ui-contrast.py` (WCAG, text on the face
  it sits on): date and time ink on inset 9.45; money digits danger on clock face 5.31; tooltip
  ink 9.06; small text (`inkSoft` on vellum) 3.69, under 4.5, left for the next package.

- **P2, HUD fixes (2026-12-05).** The can's water meter is now a 2 art pixel strip on the slot's
  lower edge (12 art pixels wide at full), so the icon shows whole. The toolbar tooltip no
  longer vanishes: the world tip in `FarmScene.initWorldTips` hid any tip on every pointer move
  over the HUD; it now hides only a tip it showed itself. Contrast: `inkSoft` is now `#6b4a33`
  (dirt 1), 5.12:1 on the inset and 4.90:1 on vellum (was 3.69); the E and H tags and the map
  labels ("Cart") sit on a vellum chip with ink text (9.06:1). Slot stack counts stay light with a
  dark outline over the slot face, not measured. `ui-contrast.py` has the new pairs.

- **P1b, shape pass on the HUD top right (2026-12-05).** `ui-dial-big`: the pale wedge was the
  azure 4 blob round the sun; the sky is now a gradient by row on both halves (day azure 2, 3, 4
  down to the horizon; night azure 0 then 1), joined by checker rows, sun, moon and stars as
  before. The hand's edge is ink over the day half and deep azure (`0x14144c`) over the night
  half, where an ink edge made a stripe. The season icons are now four 11 by 11 pieces,
  `ui-season-spring` (sprout), `-summer` (sunflower head), `-fall` (leaf), `-winter`
  (snowflake), drawn in the kit palette and shown at 2 units a pixel in the icon box (the old
  code shapes are gone). The money bar's empty right side is now a sunken inset well beside the
  coin with the digits right-aligned in it. Edits are recorded in `art-source/ui/ui-hud-p1b.py`;
  `ui-hud-seed.py` is frozen. Review: `art-source/build/review/p1b-before-after-8x.png`.

Redrawn 2026-12-25 (note 146, G3 and its ruling 2): the frame pieces are calm now. The rim is five art
pixels of smooth oak with one highlight and one shadow line, the corners have a small gold cap, and the
knotwork is left only in a short braid in the middle of a window's top edge (`ui-crest`). The source is
`art-source/ui/ui-frame.py`; the clock and energy pieces are not part of it. The menu has square icon tabs
(`ui-tabicon-*`) with the open page's name on a plate, and the name of another tab on hover. Menu pages stand
20 units lower than their own coordinates (`HOST_SHIFT` in `ui-kit.ts`). While a window made by `frame` or
`fullPanel` is open, the farm and its HUD are dimmed and the hint box and place tags are hidden (`coverWorld`).

Redrawn 2026-12-25 (note 146, G8): the clock, the money and the bars are one set in the calm rim, drawn at
two units a pixel, from `art-source/ui/ui-clock.py`. One panel of 228 by 122 units (was 300 by 240 with the
money box) holds the sky dial, the date and the time, and under a fine line the weather, the season and the
money. Beside the date a red pennant means a festival today and a gift means a villager's birthday. The dial's
sky turns by angle: the hand reaches dusk at about 5 pm and night at about 8 pm. The energy and health bars
carry their letter on a vellum plate in the frame. The toolbar keeps its size and place.

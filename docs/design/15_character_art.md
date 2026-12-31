# 15 Character art: portraits and a shared sprite body

Status: proposed 2026-10-27. The shared body was agreed with the owner. The
details below are suggestions to settle before the art pass (#58) or the
customisation work (#133). Nothing here is built in the game. It answers the
open question in `10_customisation.md` ("does the character look change the
sprite in the world, or only a portrait?") and touches the cut order in
`13_m3_scope.md`.

## Why

A test on 2026-10-27 turned the owner's pencil drawing of a witch into two
things: a cutout portrait and a 16 by 32 walking sprite with four directions
and four walk frames. Both read clearly as the same character. The test showed
where the cost is. A portrait is cheap and keeps the hand-drawn look. A walking
sprite is about 16 frames of pixel art, and doing that by hand for every
character does not scale.

## Decisions

1. **Portraits are pixel art from the owner's pencil** (owner, 2026-11-29, replacing
   "hand drawn, pencil kept"). The owner draws each person in pencil; Claude turns the
   drawing into a 64 by 64 pixel portrait shown at 2x in conversation (128 pixels on the
   960 by 540 screen; 4x until the ruling of 2026-12-29 below), as the witch test did (`art-source/witch-pixel-portrait-test/`, note 99):
   material ramps from the shared palette, a tinted outline, then a hand pass on the face.
   One style with the pixel world. Stardew portraits are 64 by 64 too (SC-22).
   - **Size in conversation: Medium** (owner, 2026-12-29, from four mock-ups in the game). The whole portrait at 2x
     stands in a well of 160, and the box grows to 256 high when someone with a portrait speaks. Lines without a speaker
     keep the small box (184 high). Heart scenes aim their camera lower, so people stand clear of the taller box.
   - **Social list** (owner, 2026-12-29, "portraits in 'social' need adjustment"): each row shows 48 of the 64 pixels at
     1x, hair to collar, in a well of 56 with a thin frame. Rows are 64 high, six to a page. The guide's small wells have
     the thin frame too.
   - **Claude's version first** (owner, 2026-12-29): Claude draws every portrait first, 64 by 64, and the owner's pencil
     drawings replace them one by one as they come. Both work from a written sheet for each person in
     `docs/portrait-sheets/`, which never shows Claude's drawings, so that they do not steer the owner's.
   - **Replacing one:** put the new 64 by 64 picture, on the shared palette, in place of
     `art-source/portraits/<id>.png` and run `npm run art:export`. That is all; if the face sits elsewhere in the
     picture, move its point in `src/content/portraits.json`, which the small boxes crop to. People without a picture
     still show their sprite's head.
   - **The first six from pencil** (owner, 2026-12-31): Odette, Aurelle, Bramwell, Dilly, Dunmar and Korvi, drawn by
     S. Schuster (copyright: `LICENSE-CONTENT.md`; the drawings themselves stay out of the repo). Where a drawing differs from
     its sheet, the drawing wins, so Odette and Bramwell have small round ears. The PNGs are the source.
   - **Colours:** the export puts portraits on the muted `home` palette, which is for the land. The six keep the shared
     palette's own colours, as approved: add a new pencil portrait to `TRUE_COLOURS` in `scripts/art/export_portraits.py`.
   - **The walking figure follows the portrait** (owner, 2026-12-31): hair, skin, clothes, beard and spectacles, through the
     optional fields of note 121.
   - **Expressions vary per person** (owner, Stardew; SC-228): every person has a neutral
     portrait, and others (happy, sad, surprised, angry and so on) as their lines and
     heart events need. Claude makes the extra expressions by redrawing the eyes, brows and
     mouth on the neutral portrait. A dialogue line names its expression; a missing one
     falls back to neutral.
   - **No player portrait in dialogue** (owner). The player still has a character view:
     the Pack tab beside the worn slots, the wardrobe, and the player rows on Social show
     the player's layered world sprite (decision 2) scaled up, so it always matches their
     hair, clothes and hat (default, not asked; SC-229).
2. **World characters share one sprite body.** The player and villagers are
   built from one body template, 16 by 32 pixels (size confirmed by the owner on
   2026-11-29 after seeing 16 by 32 and 20 by 40 side by side in the style target,
   note 99; Stardew's size from memory), four directions (down,
   right, up, left) and four walk frames each. Characters differ by layers on
   top, not by new full sheets.
3. **Left is the right-facing row, mirrored.** Only three rows are drawn.
4. **Hats are a layer.** This makes hats in the world sprite affordable, so
   `10_customisation.md` can answer its open question with "yes, both".

## Sprite layers

Draw order, back to front:

| Layer | Notes |
| --- | --- |
| Hair, back | Long hair behind the body. Absent for short styles. |
| Body | Skin, boots and the base pose. One sheet shared by everyone. |
| Outfit | Dress, shirt or coat. Recolourable. |
| Hair, front | Fringe and side locks. |
| Hat | Sits on the head. Optional. |
| Held item | Broom, tool or basket. Optional. |

- Every layer uses the same sheet layout (4 rows by 4 columns of 16 by 32
  frames) so compositing is just stacking the same frame from each sheet.
- The head bobs one pixel on walk frames 1 and 3. Layers that sit on the head
  (hair, hat) must bob with it. Drawing them per frame is simplest. If hats
  multiply, a hat can later be one sprite per direction plus a small per-frame
  offset table.
- Hair, skin and outfit colours come from tinting grey layer art, so one hair
  shape gives many colours. Hats and held items keep their own colours.
- The finished look is composited once into a texture and cached, so drawing a
  character costs the same as drawing a single sprite.

## Walk cycle

- Frames 0 and 2 stand, frames 1 and 3 step. Idle uses frame 0.
- 100 ms a frame while moving, at the player's 80 pixels a second: one step (two
  frames) per 16 pixel tile. A slide-free stride would need far shorter frames, so the
  feet slide a little by design.
- Arms swing opposite to the feet in the front and back views. Legs scissor in
  the side view.
- A diagonal walk shows the side view: an exact diagonal turns sideways (owner,
  2026-12-04; Stardew from memory, not checked). Aiming at a diagonal tile still turns
  vertically.

## Tool use poses

Tool use (note 146 G2) has no drawn sheets. `src/scenes/toolswing.ts` makes each pose from the
approved idle cell: the near arm comes off, a new arm goes to the hand spot, and the tool's own
icon turns round that hand. Spots, angles and times are one table in `src/core/swingpose.ts`. The
rule acts on the press, so a chop shows a raise of 70 ms at most before the strike; the tool goes back up only while Use is held.
Look run: `scripts/playtest/tool-swing-look.mjs`.

## What is saved

A look is stored as ids, never as pixels: body, hair style and colour, outfit
and colour, hat. This fits the one planned save version bump in
`13_m3_scope.md`, which already gives older saves "no hat". Characters other
than the player have fixed looks in content data.

## Where the files live

- Source drawings: `art-source/` at the repo root, outside `public/` so they
  are not shipped.
- Processed art the game loads: `public/art/`.
- Every file is listed in `ASSET_LICENCES.md` with its source and licence. That
  file currently says all art is drawn in code, so the first shipped image file
  must update it.
- Placeholder pixel art can stay drawn in code (`src/scenes/art.ts`). Final
  pixel art should be image files, not code, because rectangles in code are
  slow to polish and hard for an artist to edit.

## What the test found

- The test sprite was placed pixel by pixel in code. It is recognisable but
  rough: the front-view face is a few pixels, and the hat brim is narrower
  than in the drawing because a wide brim hides the face at 16 pixels.
- The pencil portrait and a flat pixel sprite sit a little apart in style. Settled
  2026-11-29: portraits become pixel art from the pencil drawing (decision 1).
- Not checked: the sprite on real farm tiles, and on a small phone screen.
- The test code is not part of the game. It lives on the branch
  `test/witch-portrait` as a reference only (a portrait scene, a walking scene
  and `src/scenes/witch-art.ts`).

## Cost

- One body sheet, three rows by four frames, drawn once.
- A hair style is a back and a front sheet. An outfit is one sheet. A hat is
  one sheet, or four sprites with an offset table.
- A new villager is then mostly a choice of existing layers, plus one pencil
  drawing turned into a pixel portrait and its expressions. Only distinctive characters need their own sheets.

## Cuts

`13_m3_scope.md` already cuts "hats in the world sprite (use a portrait only)"
last. That stays. The body and layer system should be built only as far as
issue 133 needs: body, one hair style and a few hats.

## Open

- Who draws the final pixel body: the owner, a commissioned artist, or an
  asset pack? An asset pack needs a licence check first (`ASSET_LICENCES.md`).
- Do child or tall villagers need a different body? If yes, they get their own
  shared template.
- Frame and portrait sizes are Stardew's, recalled from memory and not checked
  against the game.

## Built

2026-12-04 (issue #1056 package 3), structure pass only: the player's layers on the
16 by 32 body, short hair, shirt, trousers and boots, in the version 10 style of
`art-source/objects/villager.png`.

- Sources: `art-source/people/<layer>.png`, indexed, 4 frames by the rows down, right
  and up (64 by 96), seeded by `art-source/people/body-seed.py`; `review.py` there
  writes the review images. Layers, back to front: `hair-short-back` (empty for short
  hair), `body`, `boots`, `trousers`, `shirt`, `hair-short-front`, `hat` (one brimmed
  straw hat for every worn hat).
- Ramps: body on `skin` (eye white `linen 4`, pupil `hair 0`, fixed), brows and hair on
  `hair`, shirt on `cloth`, trousers and boots on the new core ramp `wool` (`o`, a
  neutral warm grey); the hat on `thatch` with a `cloth` band.
- Walk: the upper body (head, hair, hat, shirt, arms, belt) drops a pixel on frames 1
  and 3; in the side row the near hand shows through a hole in the shirt.
- Sheets: `art/people/people-<layer>.png`, keys `people-<layer>-<down|right|up>-<frame>`;
  recolourable layers carry `ramp` and `tones` in their name files. No game code uses
  them yet (package 4). A shape pass follows; after it the PNGs are the source and the
  seed is frozen.

2026-12-04 (issue #1056 package 3b), shape pass: the side head got a fringe that slopes
down toward the face, a rounder back and a profile with brow, nose and chin; the side
arm swings 2 pixels a step and has a two row shaped hand; the torso lost one plain row
so the legs are one row longer (head height and feet row unchanged); the down view neck
and mouth are lighter; the hat is one row shorter, so a little fringe shows under the
brim. The PNGs are now the source and `body-seed.py` is frozen.

2026-12-04 (issue #1056 package 4), hookup: `src/scenes/art-body.ts` composites the layer
cells once, at the first farm scene, into the canvas texture `player-body` (16 frames of
16 by 32, named `<dir>-<frame>`, left being the right cell mirrored) and the down idle
frame into `player`. Each recolourable layer maps its six name-file tones to the same
step of `lookTones` (`src/core/body.ts`, base at step 3 for cloth and hair, step 4 for
skin) from `PLAYER_LOOK`; eye whites and pupils stay as drawn. The player's worn shirt
and trousers do not yet colour the body (the old painter did not either). Frame 0 is idle
and on the horse; walking cycles 0 1 2 3 at 130 ms. The origin is (0.5, 30/32), so the
feet stay on the old world point. The hat is still its own sprite, now the
`people-hat-<dir>-<frame>` cell on the same origin and position, tinted as before. Remote
players pick a frame from their sent facing and from moving between updates. `paintPlayer`
is gone; villagers still use the 16 by 16 `paintPerson` (moving them is a follow-up).

2026-12-04 (issue #1056 package 2c), walk pass: the step frames 1 and 3 were redrawn so
the cycle reads as four moments, not two. Down and up: the stepping foot lifts 2 pixels
on a shorter leg while the other stays planted, and the hands swing 2 pixels each way
against the body (4 pixels apart), the sleeve following. Side: a wider diagonal scissor
with the trailing heel up, and the near arm swings 3 pixels forward or back with a
slanted sleeve. Frames 0 and 2, the faces, hair and hat are unchanged. The frame time
went from 130 to 100 ms (`WALK_FRAME_MS`, now also used by the sheet build in
`art-body.ts`), one step per tile at 80 pixels a second.

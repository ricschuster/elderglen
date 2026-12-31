# 121. The new game screen and the player's people

Status: draft, design session with the owner 2026-12-04. Not built. It widens note 15 (one
shared body) to a body per people and sex, note 10 (character look) to a full character
creator, and moves the farm choice (note 32, `FarmChoiceScene`) onto the same screen. The
pet is its own note, `122_pet.md`. Open questions at the end.

## Why

The owner, 2026-12-04 (priority item 2b): a new game should start on one screen like
Stardew's character creator: name, farm name, a favourite thing, the player's look with colour
sliders and a random button, the pet and the farm type, with a live preview. Today a new game
goes from the title to the farm type cards and straight into the game; the player has one
fixed look (`PLAYER_LOOK`) and the name "farmer".

## Rulings (owner, 2026-12-04)

1. **One screen** with a live preview holds the name, farm name, favourite thing, the look,
   the pet and the farm type.
2. **The player picks a people:** human, elf, wizard, halfling (Brimmer) or dwarf, the five
   peoples of note 09. The witch is a wizard and the Dawn Carriers are an order, not a people.
   A sixth people would be a new body frame later.
3. **Two bodies per people, female and male.** Ten bodies in all.
4. **Each people has its own height and build** inside the 16 by 32 cell (note 15 size; 16 by 36 since ruling 15):
   halflings and dwarves shorter, dwarves broad, elves tall and slim, humans and wizards in
   between.
5. **The people is look only (Stardew):** no perks, no penalties. The farm type carries the
   gameplay choice.
6. **Villagers nod to the player's people in a few lines;** the story and the ring 2 reveals
   (note 09) stay as written. An elf player, for example, hears that elves are rare in the
   valley.
7. **A large set of look parts from the start (Stardew):** many hairstyles and accessories,
   not a small first set. Counts below are placeholders.
8. **The favourite thing is named in a few villager lines (Stardew),** for example in a heart
   event or a festival line, and saved with the game.
9. **The pet choice is on this screen (Stardew);** the pet itself is designed in note 122.

## The bodies (proposed, not asked)

The art cost grows with every body a layer must be drawn for, so the bodies share as much as
they can:

- **One head for everyone.** All ten bodies use the same head size and position relative to
  the shoulders, so hair, hats, eyes, beards and glasses are drawn once and fit every body.
  Peoples differ below the neck, plus small head marks in the body layer (elf ears, a dwarf's
  heavier brow). The head moves up or down with the body's height; each body has a head
  offset, as note 15 already plans for hats ("a per-frame offset table").
- **Five fits for clothes** (ruling 17): tall and slim (elf), middle (human), lean
  (wizard), short (halfling), short and broad (dwarf). A shirt or trousers is drawn once per
  fit, with a female mask (ruling 18), so five drawings and their masks, not ten. Where a
  shape must differ (a skirt), it is its own piece, not a per-sex copy.
- **Proportions,** redrawn 2026-12-04 on rulings 15 to 18 (issue #1056 package 2e, a
  proportions study: `art-source/people/bodies-seed.py` writes the ten down idle cells to
  `art-source/people/bodies/`, `bodies-review.py` the review images). Rows of the 16 by 36
  cell; the middle body is the approved human male, pixel for pixel, 4 rows down; feet on
  rows 33 to 35 for all. Head offset is against the human (negative is up); hands give the
  skin column of the left hand, male and (female):

  | Body | Head offset | Hair top | Torso rows | Hip rows | Leg rows | Shoulders | Hands | Fit |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | human f, m | 0 | 5 | 6 (19 to 24) | 3 | 4 | 14 columns | 2 (1) | middle |
  | elf f, m | -3 | 2 | 6 (16 to 21) | 3 | 7 | 12 columns | 3 (2) | tall |
  | wizard f, m | 0 | 5 | 6 (18 to 23) | 3 | 5 | 12 columns | 4 (3) | lean |
  | halfling f, m | +3 | 8 | 5 (22 to 26) | 2 | 3 | 14 columns | 2 to 3 (1 to 2) | short |
  | dwarf f, m | +3 | 8 | 6 (22 to 27) | 1 | 3 | 16 columns | 2 to 3 (1 to 2) | broad |

  Heights, hair top to sole: elf 34 rows, human and wizard 31, halfling and dwarf 28. The
  hat (one row over the hair) clears the elf's head with a row to spare.
  The **wizard** stoops: the shoulder row sits level with the chin (the shirt tucks behind
  it, so no neck shows), the torso narrows from 8 columns to 6 at the waist, the legs are
  3 pixels wide and longer, and the sleeves run 2 rows past the hem, so the hands hang on
  the thighs. The **halfling's** adult cues: the belly bows the torso out to the full 16
  columns, lit in the middle, and hangs over the middle of the belt; hands 2 pixels wide;
  boots 5 wide. The **dwarf** has square shoulders over the full 16 columns tapering in to
  the hands, a longer torso, the same 2 pixel hands and 5 pixel boots. Head marks in the
  body layer: elf ears pointing up and out past the hair, a dwarf brow ridge and broader
  nose, a wizard's longer nose. The **female** body of each fit: sloped, narrower shoulders
  (the shoulder row three pixels narrower a side), the last two arm rows and the hands a
  pixel further out, the waist and hips a pixel wider a side, lashes at the outer eye
  corners and a chin a pixel narrower a side. The hands sit over the clothes, which are
  masked under them. Halflings and dwarves stand the same height: a shorter halfling would
  lose the leg rows that keep it from reading as a child.
- **Shape pass (2026-12-04, package 2e-b):** the PNGs are now hand-shaped and the seed is
  frozen. The wizard gets a neck sliver (row 19) and narrow sloping shoulders instead of
  pads; halfling and dwarf hands get a dark outline column against the trousers; female
  sleeves step out over two rows, not one; the halfling's belly tapers to a round bottom;
  the elf's legs stand a 2 pixel gap apart.
- **Owner's look (2026-12-04): the bodies look good.** Approved as the proportions for all
  ten bodies. Next: walk frames for the ten bodies, the clothes per fit, then the hookup to
  16 by 36 in the game.
- **Replaced:** the first study (package 2d) in the 16 by 32 cell: human 0, elf -1 (one row
  taller), wizard the human below the neck, halfling +3, dwarf +2; four fits; female
  shoulders only. Rulings 15 to 18 replaced it.
- **Villagers use the same ten bodies.** The Brimmers of Hearthwell are halflings, so most
  of the village moves to the short body when the villagers move onto the shared body (the
  follow-up of #1056).
- Same sheet layout as note 15: four walk frames, rows down, right and up, left mirrored.

## The look parts (placeholder counts, note 07)

Each part is a layer on one ramp, recoloured by the game (note 15, #1056):

| Part | First build | Colour |
| --- | --- | --- |
| People and body | 5 peoples by 2 | skin tones per people (ruling 11) |
| Hairstyles | 30 (draft list below) | hair hue, saturation and value sliders |
| Eyes | 1 shape, coloured | eye colour slider |
| Accessories | 16 (draft list below) | some take the hair colour, the rest fixed |
| Starting shirts | 12 | shirt sliders (note 96 dye sliders) |
| Starting trousers and skirts | 6 | trouser sliders |
| Boots | 4 | fixed |

Hats are not on this screen: they stay earned (note 10).

The starting shirt and trousers become owned wardrobe pieces (note 96), so the player can dye
or swap them later.

## The screen (proposed, not asked)

- **Left half:** the live preview, the player at 4x on a patch of grass, turning slowly
  through the four facings, with the pet beside them. Tapping it turns it by hand.
- **Right half, top to bottom:** name, farm name, favourite thing (text fields; on a tablet
  they raise the on-screen keyboard); people (five buttons) and body (two); then one row per
  look part with arrows and a number ("Hair 7 of 24") and its colour sliders; pet (note 122);
  farm type (the cards of `FarmChoiceScene`, smaller, with the perk line).
- **A random button** picks every look part and colour (not the names or the farm type).
- **OK** starts the game once the name and farm name are filled; **Back** returns to the
  title. Names: 1 to 12 characters, placeholder.
- Works by touch on the tablets and by mouse; the keyboard can reach every row.
- The player's look is saved as a record of part ids and colours (`people`, `body`, `hair`,
  `accessory`, `shirt`, `pants`, `boots`, colours), composited once at load as today.

**A guest in a two-player game** (note 53, "Look and name" is per player) sees the same
screen without the farm name, farm type and pet.

## Built

- **The creator screen, first cut (2026-12-04):** `CreatorScene` replaces `FarmChoiceScene`
  (the title's New game opens it). Left: the live preview at 4x turning every 1.2 s (tap to
  turn) and the pet as a coloured square with its initial. Right: name, farm name, favourite
  (typed, or the browser prompt on touch), people, body, the eight skin tones, hair, eye,
  shirt and trouser colours (hue, saturation and value bars; keys: Left and Right hue, Shift
  value, Alt saturation), boots, pet kind and coat, farm type with its perk line; Random
  (look only), OK (needs a name and farm name) and Back. Up, Down or Tab reach every row and
  the buttons. The record is `PlayerLook` in `src/core/look.ts`, saved as `look` (old saves
  load the default); the farm scene paints the player from it (`?body=` still overrides the
  body). Not yet: hairstyles, accessories, garments, the mirror (ruling 10) and the guest
  variant. The eye colour is drawn on the sprite since package A1 (the eye layer).
- **Walk, down and up rows (2026-12-04, issue #1056 package 3a):**
  `art-source/people/walk-seed.py` writes one sheet per layer per body to
  `art-source/people/walk/<people>-<f|m>/` (64 by 108, rows down, right and up). It puts the
  approved player walk (a one row bob, the lifted foot, the 4 pixel hand swing) on each
  body's own shape: the elf lifts 3 rows, human and wizard 2, halfling and dwarf 1; the up row
  is the shared back of the head on the body's head offset. The human male is the approved
  sheet, pixel for pixel. `walk-review.py` writes `walk-down-up-4x.png` and
  `walk-down-ten.gif`. The right row is empty: package 3b draws it, then 3c is the shape pass.
- **Walk, right row (2026-12-04, issue #1056 package 3b):** `art-source/people/walk-side-seed.py`
  fills the right row: the approved side walk resampled band by band onto each body, the stride
  and heel lift scaled with leg length, and the fit's profile (the elf's ear tip and slim torso,
  the wizard's stoop, long nose, hand on the thigh and 3 pixel legs, the halfling's belly over
  the belt, the dwarf's deep chest and brow, broad hands and longer boots, the female lash, chin
  and wider hand swing). `walk-review.py` adds `walk-right-4x.png` and `walk-right-ten.gif`.
- **Walk, right row shape pass (2026-12-04, issue #1056 package 3c):** the right rows are
  hand-shaped and `walk-side-seed.py` is frozen: the wizard stoops with a rounded upper back on
  thin straight legs, the dwarf is barrel-chested with cuffs as broad as its hands, the elf's
  pointed ear sits on the side of the head (it is cut into the elf's hair layer, so other hairs
  need the same cut), the halfling's arm crosses over its belly, and lifted heels get a sole.
- **Walk, down and up shape pass (2026-12-04, issue #1056 package 3d):** the wizard's lifted leg is
  widened to sit straight over its boot beside the planted one, and the dwarf's hands are trimmed
  clear of the boot tops; `walk-seed.py` is frozen, so the walk sheets are now the source.
- **Hookup (2026-12-04, issue #1056 package 4):** the game reads the ten bodies at 16 by 36.
  `npm run art:export` writes `art/people/<body>/people-<body>-<layer>` (layers as in the
  source, plus `hat`: the one hat drawing padded 4 rows on top and moved by the head offset,
  human and wizard 0, elf -3, halfling and dwarf +3). Keys are
  `people-<body>-<layer>-<dir>-<frame>`; `sheetCell(frame, layer, body)` builds them, and
  `BODY_IDS`, `DEFAULT_BODY` and `parseBodyId` are in `src/core/body.ts`. `BODY_H` is 36 and
  `PLAYER_ORIGIN_Y` is 34/36: the old 30/32 plus the 4 rows the human sheet gained on top, so the
  sole stays on the same world pixel. For testing the body comes from the URL parameter
  `?body=elf-f` (default `human-m`), read in `makeArt`; there is no save field yet, the creator
  screen will own that. Remote players show the local body until the wire carries one.
- **Hairstyles 1 to 15 (2026-12-05, package H1):** `art-source/people/hair-seed.py` writes
  `art-source/people/walk/<body>/hair-<id>-back.png` and `hair-<id>-front.png` for the 14 new
  styles of the table (crop to low-tail; hair-short is untouched), the same sheet layout and
  hair ramp as hair-short. Each style is drawn once on the human male's head as a silhouette
  per row (front, back and a swinging tail), shaded by rule: outline at step 0 (step 1 where a
  fringe meets the skin), a highlight at the upper left of the crown, a shadow down the right
  and the bottom, and a texture (plain, strands, curls or waves); the back layer a step darker.
  Frames 1 and 3 drop a row with the bob; a tail swings a pixel. The other nine bodies take a
  translation per cell measured from hair-short (0 for human and wizard, -3 for elves, +3 for
  halflings and dwarves, the same in every cell). The elf ear cut: where the elf body differs
  from the same sex human body in the head rows, plus hair-short's own cut, removed from the
  front layer in every row, so the ears poke through bobs and long hair. The seed asserts that
  this reproduces every body's hair-short pixel for pixel. It never writes hair-short or a style
  in `FROZEN`, and refuses existing files without `--force`; `--review` writes
  `hair-1-15-4x.png` and `hair-1-15-walk.gif`. `npm run art:export` writes
  `art/people/<body>/people-<body>-hair-<id>-back|front`; the boot globs in `art-sheets.ts` and
  `art-body.ts` leave every hairstyle but hair-short out (`tests/art-hair-boot.test.ts`), so
  the hair choice must load its sheets when it is wired. **For the shape pass (H1b):** the
  curls are a regular dot grid, the messy tufts and the curl outlines are single pixels, the
  long-wavy edge steps in two-row waves, the quiff's side view, the ponytail's side tail (3
  columns, attached at the crown back) and its down-row peek at the right of the head, the
  long styles' down row (front strands to the shoulders, a back layer 1 pixel outside the
  human shoulders), long and long-wavy reaching the belt on halflings and dwarves in the up
  row, and the elf ear holes in the side view of bobs. Empty back layers are written too.
- **Hairstyles 1 to 15, shape pass (2026-12-05, package H1b):** the 14 styles were shaped by
  hand with px on the human male's sheets (`art-source/people/walk/human-m/hair-<id>-*.png`),
  which are now the source; frames 1 to 3 of each row are the idle cell with the walk's bob
  and the tail's swing, as before. What changed: curls-short and curls-mop are clumps with a
  lumpy outline (no dot grid); messy has uneven, leaning tufts; the ponytail is pulled back
  with a tie at the crown, hangs from it behind the head in the side view, falls down the back
  of the head in the up row and peeks out at the right of the head from the front; the
  quiff's side view rises and curls over the forehead with short sides; the long styles' down
  row has shaded strands over the shoulders instead of dark two pixel stripes; long-wavy's up
  row has wavy strands and a ragged end. `art-source/people/hair-derive.py` writes the nine
  other bodies from the human male: the same per cell translation and elf ear cut as H1 (via
  the seed's `measure`, which still asserts that it reproduces hair-short on every body), hair
  touching the elf ear takes the outline tone so the ear sits cleanly in the hair, and the
  per-body overrides in its `PATCHES`: long and long-wavy lose three rows from row 19 on
  halflings and dwarves, so they end round the shoulder blades. Rerun it after any edit to
  the human male's sheets. `hair-seed.py` is frozen: every style is in `FROZEN`, so it writes
  nothing, not even with `--force`; `--review` still writes the review images.
- **Hairstyles 16 to 30 (2026-12-05, package H2):** pigtails, bun, buns, braid, braids-two,
  crown-braid, undercut, mohawk, shaggy, wild, swept, tufts, bald, bald-ring and hooded are
  seeded by `hair-seed.py` (same method as H1: span-built silhouettes on the human male's head,
  shaded by rule) into `art-source/people/walk/human-m/hair-<id>-back|front.png` only, then
  `hair-derive.py` writes the nine other bodies (its `PATCHES` also shorten braid and
  braids-two by 3 rows from row 19 on halflings and dwarves). Every body's translation is
  checked, so wild and shaggy stay inside the cell on elves. `HAIR_STYLES` in
  `scripts/art/export_glimpse.py` has all 29 ids; boot still loads only hair-short. Swing: a
  tail left on the head mass leaves its own tone underneath, and the seed asserts that no cell
  has a hole in the head hair (rows to 18, columns 2 to 14) in any frame, so only the hanging
  part moves (the ponytail and low-tail up rows still have the gap; H2b fixes them). The braid
  tails use a `braid` texture (checker of dark and light); the crown braid and the braid over
  the shoulder in the down row use explicit `B`/`D` tones. Bald is empty in both layers.
  `--review` also writes `hair-16-30-4x.png` and `hair-16-30-walk.gif`.
  **Hit list for H2b:** pigtails' down tails are thin 1 to 2 pixel strips that read faintly;
  the braid texture is a plain checker with no tip; bun and buns are small blobs with no
  outline against the head; the buns' side view bun merges into the head; crown-braid's side
  band lacks a clear crown; the undercut and mohawk buzz is flat `B` with no outline or
  highlight and hard edges; wild's curl texture is busy at 1x; the hooded cowl's last row
  draws a line across the arms; bald-ring's crown edge and the elf ear holes in side views;
  tufts' tuft shapes; swept's back layer at the ears. Then freeze the 15 in `FROZEN`.
- **Hairstyles 16 to 30, shape pass (2026-12-05, package H2b):** the 15 styles were shaped
  with px on the human male's sheets, which are now the source (`hair-derive.py` writes the
  other nine bodies). Swing fix: frames 1 to 3 of every row are the idle cell with the walk's
  bob, and only the hanging part swings; `TAILS` in `hair-derive.py` names that part per style
  and view (rows from `r0` down, columns `c0` to `c1`). The ponytail and low-tail up rows no
  longer leave a bald column or a hole at the neck. `hair-derive.py` checks the shaped sheets
  of every swinging style (ponytail, low-tail, pigtails, braid, braids-two) before it writes:
  no idle pixel of the head mass (rows to 18, columns 2 to 14, outside the tail) may be empty in
  a later frame. What changed: pigtails are tied behind and below the ears and hang as 4 pixel
  tails over the shoulders in the down row, with a centre parting from behind; braids are a
  zigzag of lobes with an outline, a tie and a tuft at the tip (one over the right shoulder, two
  over both); bun and buns have an outline and a dark seam where they meet the head, and the
  side view bun sits clear at the back of the crown; crown-braid's band has outlines above and
  below and a full crown above it; the undercut and mohawk buzz has an outline, a stipple, a
  small highlight and a shadow next to the long hair; wild is clumps (as curls-mop) instead of a
  checker; the hooded cowl ends on the shoulders instead of drawing a line across the arms;
  tufts are more ragged; bald-ring's crown edge is a soft seam; swept's back layer at the ears
  is a filled strip. The diagonal dark stripes on the back of the head (pigtails, bun, buns,
  hooded, crown-braid, bald-ring) are gone; pigtails and buns have a real parting instead.
  Not fixed: the dark marks on the elf's bald side view are the elf body's own ear outline over
  the scalp (`walk/elf-*/body.png`, right row), not the hair, so they need a body fix. All 15
  styles are in `FROZEN`.
- **Villagers on the shared bodies (2026-12-05, package V1):** the 30 villagers are drawn from
  the ten layered bodies instead of the old 16 by 16 painted variants. `src/core/villager-look.ts`
  resolves `villager-looks.json` (body, skin hex from the index, hairstyle, colours) and holds
  `villagerBody(raw)`, the one place the drawn body is chosen (child villagers draw the adult
  body until the child bodies land, see V2). `art-body.ts` has one compositor, `paintBody`, for the
  player and the villagers (hairstyle is a parameter); `paintVillagers` makes one texture
  `villager-<id>` per villager (16 frames `<dir>-<n>`). Only hair-short is eager at boot;
  the styles the villagers wear load on demand (`hairSheets` in `art-sheets.ts`, called by
  `BootScene`). Sprites in `farm-walkers.ts` face and walk by movement; portraits, heart events,
  the wedding and the pet arrival use the `down-0` frame. Outfits are unused (ruling 20).
  Review sheet: `scripts/villager-review.mjs` writes `art-source/build/review/villagers-bodies-4x.png`.
- **Child bodies (2026-12-05, package V2):** `halfling-child-f` and `halfling-child-m`
  (ruling 19), seeded by `art-source/people/child-seed.py` from the adult halfling sheets in
  `art-source/people/walk/halfling-child-<f|m>/`, every layer (body, shirt, trousers, boots
  and all 30 hairstyles) by one transform per cell, so they stay in register. Five rows
  shorter than the adult halfling: two belly rows of the torso (adult rows 24 and 25, which
  follow the walk bob), the belt row the belly hangs over (28), one leg row (31) and one boot
  row (34) are cut, and the rest drops to the feet (soles still on rows 33 to 35). Below the
  chin: torso 3 rows, belt and hands 2, legs 2, boots 2 (adult 5, 3, 3, 3). The down and up
  rows lose a column each side of the middle from the shoulders to the belt, so the torso is
  12 columns with the arms, no belly; the right row is unchanged. The shared head comes 5 rows
  lower: hair top 13, 23 rows hair top to sole (adult 28), head offset +8 against the human
  (the hat export uses it). Exported to `art/people/halfling-child-<f|m>/`. In the game the
  child bodies are `CHILD_BODY_IDS` in `src/core/body.ts`, villager-only: not in `BODY_IDS`,
  so `parseBodyId`, saves and the creator never give them; `villagerBody` returns
  `childBodyOf(adult)` for `child: true` (a people without child bodies keeps the adult one).
  Review: `art-source/people/child-review.py` writes `art-source/build/review/child-bodies-4x.png`.
  Seed, not shaped: a shape pass package follows; rerun with `--hair` only after
  `hair-derive.py`, once the body layers are shaped.
- **Child bodies shape pass (2026-12-05, package V2b):** the body layers in
  `art-source/people/walk/halfling-child-<f|m>/` were redrawn below the chin by hand in every
  cell and are the source now. Down and up: four shirt rows (shoulders, two chest rows, hem
  with dark cuffs) instead of three and the belt row, so the torso reads as a small body, not a
  strip; the hands sit at the hips (two rows, the cut belt row is gone), then two leg rows and
  the two boot rows; feet still on rows 33 to 35, total height unchanged. Walk frames 1 and 3
  have the same four shirt rows over the bobbing head, one hand high and one low, the hips row
  over the lifted boot, no stray belt or trouser pixels between hand and hem. Right view: the
  torso is 7 columns (adult width before), the arm a single sleeve with a dark cuff and the hand
  at the hip; walking, the sleeve swings back (frame 1) or forward (frame 3) to the hand.
  Girl and boy: the adult female cue (ruling 18, waist and hips) is dropped on children; the
  girl keeps the female face and chin and has softer shoulders (the top shirt row 8 columns,
  the boy's 10). Hair on the child sheets: tufts' side locks hug the temples and hang down
  instead of sticking out at eye level (they read as pointy ears from the front), and from the
  back they flare one column, not three; pigtails end on the shoulders (front and back) instead
  of covering the arms to the hands, the swing in walk frames 1 and 3 is dropped for the bob.
  Curls-mop and bob-fringe sit right unchanged. `child-seed.py` is frozen: it refuses without
  `--hair`, and `--hair` skips `FROZEN_HAIR` (the four children's styles). Review:
  `child-review.py` also writes `art-source/build/review/child-walk.gif`.
- **Eyes and face items (2026-12-05, package A1):** the eye colour is drawn. The iris
  moved out of every body sheet into its own layer, `art-source/people/walk/<body>/eyes.png`
  (all twelve bodies, the children too; `eyes-split.py`, one time, `--check` verifies): an
  iris pixel is a hair step 0 pixel beside a linen eye white, 2 a side from the front and 2
  from the side, none from behind; the whites, the outline and the female side lash stay in
  the body. The layer is on the hair ramp, upper pixel step 0 (pupil and lid shadow), lower
  step 2 (the colour), exported as `people-<body>-eyes` (ramp `h`), drawn over the body and
  recoloured to `eyes` for the player (`personLookOf`) and the villagers (`BodyColours.eyes`).
  At the default `#3a5a8a` the old fixed pixels (51, 11, 27) become (35, 37, 62) above and
  (51, 74, 115) below: the upper pixel stays near black, the lower one now reads blue. Pixel
  for pixel was not kept on purpose: a step 0 iris looks black in every colour, so the choice
  would not show. The nine face items (freckles, blush, glasses-round, glasses-square,
  monocle, earring, flower, scar, eyepatch) are drawn once on the human male by
  `acc-seed.py` (`walk/human-m/acc-<id>.png`, refuses without `--force`, `FROZEN` empty) as
  structure only, and `acc-derive.py` writes the eleven other bodies: a translation per cell
  from the eye rows (asserted equal to hair-short's for the ten adults; children +8), the elf
  ear cut on the earring and the flower, and a check that no item piece floats off the head.
  Layer order (`FACE_ITEMS` in `src/scenes/art-body.ts`, `bodyLayers(hair, item)`): freckles,
  blush and scar under the hair front layer; glasses, monocle, eyepatch, earring and flower
  over it. Colours, fixed: freckles amber 2, blush paint 4, scar paint 3, round glasses bark 1,
  square glasses silver 1, monocle gold 2 with a gold 1 chain, earring gold 3 and 1, flower
  root 5 and 4 round a bloom 1 heart, eyepatch wool 0 and 1. The one sided items (monocle,
  eyepatch, flower, scar) sit on the wearer's right: the left of the screen from the front,
  the side view, the right from behind; walking left they mirror to the other side. Up row:
  only the earring, the flower and the eyepatch strap. Exported as
  `art/people/<body>/people-<body>-acc-<id>`, left out of the boot globs
  (`tests/art-face-items.test.ts`); the picker package loads and wires the choice. Review:
  `acc-face-4x.png`, `eyes-4x.png`, `acc-face-walk.gif`, `eyes-game.png` (green eyes in the
  game). **For the shape pass (A1b):** the square glasses read as a solid band (top and bottom
  bars run across the bridge), the round glasses' two rings touch at the bridge; the scar is
  two pixels and faint; the earring is a two pixel drop; the flower is a plus sign; the
  eyepatch strap is a stepped one pixel line (front, side and back should meet round the
  head); freckles are a regular pattern; the monocle chain ends at the jaw. Then freeze the
  ids in `FROZEN` and rerun `acc-derive.py`. The other review scripts (`walk-review.py`,
  `child-review.py`, `bodies-review.py`) do not stack the eye layer, so their images show no
  iris; `hair-seed.py --review` does.
- **Facial hair (2026-12-05, package A2):** the six items of ruling 14 (stubble, moustache,
  beard-short, beard-long, beard-braided, sideburns) are drawn once on the human male by
  `art-source/people/beard-seed.py` (`walk/human-m/acc-<id>.png`, refuses without `--force`,
  `FROZEN` empty) and `beard-derive.py` writes the eleven other bodies with the face items'
  translations (`acc-derive.py`), the elf ear cut on the sideburns and the float check. They
  are drawn on the hair ramp (steps 3 body, 4 light, 2 and 1 shade) and exported as
  `art/people/<body>/people-<body>-acc-<id>` with `ramp` `h` and the six tones, so the picker
  recolours them to the hair colour like a hairstyle (`personLookOf` hair). Left out of the
  boot globs with the face items; `LAYER_META` skips them, so the picker package must call
  `noteLayerMeta` for them as `loadVillagerHair` does for styles. Facial hair is its own slot:
  `bodyLayers(hair, faceItem, facialHair)` puts it over the shirt and the under-hair face
  items (freckles, blush, scar), under the hair front, so glasses, monocle and eyepatch draw
  over a beard (`FACIAL_HAIR` in `src/scenes/art-body.ts`, `tests/art-facial-hair.test.ts`).
  Down and side views only, no up view (a beard does not show from behind, so the sideburns
  vanish there too); frames 1 and 3 drop a row with the head, so the long beard slides on the
  chest. Children get the sheets too for a complete set; no villager child wears one. Review:
  `beard-seed.py --review` writes `a2-facial-hair-4x.png` and `a2-facial-hair-walk.gif`.
  **For the shape pass (A2b):** every item is a flat fill with no outline; stubble is a
  regular dither; the moustache is a plain bar with no lift or droop; beard-short is a mask
  with a hard cut at the jaw and a flat chin row, and the sideburns join its top as a stripe;
  beard-long and beard-braided are straight tapers (the braid a two column zigzag, the tie a
  plain step 1 pair); the side views are the down shapes squeezed, and the beard edge does not
  meet the cheek outline at column 13; on the dwarf and halfling the long beard crosses the
  belt rows, on the female bodies it ignores the waist; step 4 highlights are a flat band.
  Then freeze the ids in `FROZEN` and rerun `beard-derive.py`.
  **A2b (2026-12-05, shape pass done):** the six items are redrawn by hand on the human male
  and frozen. Edges carry step 2 (step 1 at tips and ties) against skin and shirt; stubble is
  a soft jaw shadow in clumps; the moustache has a lifted centre and drooping tips; the short
  beard is fuller on the cheeks with a wavy hem; the long beard and the braided beard have
  wavy taper edges and strand highlights (steps 3 and 4 alternate); the braid is a plait of
  step 1 gap chevrons on step 3 and 4; the side views are redrawn in profile (sideburn
  column, jaw, chin pushed past the face outline); the sideburns are two columns and longer.
  The long and braided beards now end on the shirt hem row (24 on the human male), and
  `beard-derive.py` trims the taper on shorter bodies (children, wizard side) so none crosses
  the belt rows. Child braids lose some plait rows; no villager child wears one. Review:
  `a2b-before-after-8x.png`.
- **Face items shape pass (2026-12-05, package A1b):** the nine items were redrawn in
  `acc-seed.py`'s `ITEMS` (human male), written once with `--force`, then all nine ids put in
  `FROZEN` (the PNGs are the source now) and `acc-derive.py` and the face part of
  `export_glimpse.py` rerun for the other eleven bodies. Fixed colours and layer order are
  unchanged. Square glasses: three wide bars with the inner corners cut, so each lens is an
  open box and only the bridge row joins them; round glasses: the inner sides are gone on the
  lower lens row, leaving a one pixel high bridge. Scar: four pixels, a slash down the cheek
  (paint 3 only). Earring: a gold 1 wire over a two by two bead (gold 3, one gold 1 corner)
  hanging clear of the lobe. Flower: five petals (root 5) with a root 4 underside and stem
  round a bloom 1 heart. Eyepatch strap: one band tilted across the head, low on the wearer's
  right (above the ear) and high on the left: front rises from the patch to the far temple
  (runs of two), side runs flat above the ear and lifts at the nape, back climbs from the
  right to the left (runs of three), so the three views meet at the same heights. Freckles:
  eight dots in uneven clusters (nose bridge, cheeks), side view different. Monocle chain:
  drops past the jaw in a short curve toward the chest, front and side. Review:
  `a1b-before-after-8x.png` (before left, after right, front, side, back), `a1b-bodies-8x.png`
  (four other bodies), `acc-face-4x.png`, `acc-face-walk.gif`.

## Rulings on the open items (owner, 2026-12-04)

- **Ruling 10:** A mirror in the house reopens the look part of the creator, free, at any time. It
  changes the body, hair, accessories, eyes and skin; not the people, the names or the farm.
  Clothes and hats stay in the wardrobe (note 96).
- **Ruling 11:** Skin is a list of tones per people, about 8 each, hand picked so every choice sits well
  on the skin ramp; elves and dwarves get their own ranges. No free skin slider.
- **Ruling 12:** Claude drafts the hairstyle and accessory lists, the owner picks (draft below). The
  art draws the kept ones in packages.
- **Ruling 13:** More lines (Stardew): a first-meeting line from every villager for each people (30
  villagers by 5 peoples, 150 lines), and the favourite thing named in about 6 places (two
  heart events, a festival, the spouse, the hall ceremony, a letter). Claude drafts them in a
  writing package; the owner edits. Placeholder text until then.

- **Ruling 14:** The lists below are kept as drafted (owner, 2026-12-04). Accessories fill two
  slots: one face item (freckles, rosy cheeks, glasses, monocle, earring, flower, scar,
  eyepatch) and one facial hair (stubble, moustache, beards, sideburns), each may be none.

## Body rulings after the first lineup (owner, 2026-12-04)

The first lineup (`bodies-lineup.png`, package 2d) showed the shared head straining:

- **Ruling 15:** The cell grows to **16 by 36** for every body sheet (four rows of headroom).
  Elves stand about 3 rows above humans, and hats are not cut. The game anchors at the feet,
  so the approved sheets only gain empty rows on top. This replaces note 15's 16 by 32.
- **Ruling 16:** Halflings keep the shared head and get **adult cues on the body:** a stockier
  build, a rounder belly, broader hands and feet, a slightly wider torso, so they do not read
  as children.
- **Ruling 17:** Wizards get **a lean fifth fit:** thinner, slightly stooped, long arms, their
  own clothes fit. Five fits: tall (elf), middle (human), lean (wizard), short (halfling),
  short and broad (dwarf).
- **Ruling 18:** **A stronger female cue:** the hands move 1 pixel out on female bodies so the
  hips widen a pixel, with the narrower shoulders. Clothes take a female mask per fit.

## Villager rulings (owner, 2026-12-05)

- **Ruling 19:** The four children (Fitch, Pim, Wren, Toby, all halflings) get **child
  bodies:** a halfling girl and boy, a few rows shorter than the adult halfling, with the
  same walk rows and layers, then a shape pass. They take the shared hairstyles and colours.
  Stardew draws its children as one-off shorter sprites.
- **Ruling 20:** Until the garments package lands, villagers wear **the base shirt and
  trousers in their own colours.** Each villager's intended garment (dress, apron, vest,
  overalls) is kept in the data as `outfit` and used when the garments are built.
- **Draft looks:** `src/content/villager-looks.json` holds each villager's body, skin tone
  index, hairstyle, and hair, eye, shirt, trouser and boot colours. People and gender follow
  note 20. Claude drafted them; the owner edits that file.
- **Figures follow the portraits (2026-12-31):** a look may add `outfitColour` (draws the
  `outfit` garment, `art-source/people/outfit-seed.py`), `faceItems`, `facialHair` and `tints`;
  without them a villager looks as before. Used by odette, aurelle, bramwell, dilly, dunmar and
  korvi, after their approved portraits.

## Part lists (kept, ruling 14)

Hairstyles (30), all on the one shared head; "any" means no people leans to it:

| Id | Style | Leans to |
| --- | --- | --- |
| short | short and tidy (today's) | any |
| crop | very short crop | any |
| messy | short and messy | any |
| side-part | side part | human |
| quiff | short with a quiff | human |
| bowl | bowl cut | halfling |
| curls-short | short curls | halfling |
| curls-mop | a mop of curls | halfling |
| bob | chin length bob | any |
| bob-fringe | bob with a straight fringe | any |
| shoulder | shoulder length, loose | any |
| long | long and straight | elf |
| long-wavy | long and wavy | any |
| ponytail | high ponytail | any |
| low-tail | low tail at the neck | wizard |
| pigtails | two pigtails | halfling |
| bun | top bun | any |
| buns | two side buns | any |
| braid | one long braid | elf |
| braids-two | two braids | dwarf |
| crown-braid | braid round the head | elf |
| undercut | shaved sides, long top | human |
| mohawk | a short crest | dwarf |
| shaggy | shaggy to the jaw | wizard |
| wild | big and wild | wizard |
| swept | swept back | elf |
| tufts | tufts over the ears | halfling |
| bald | bald | any |
| bald-ring | bald crown, ring of hair | wizard |
| hooded | hair under a hood | wizard |

Accessories (16), one face item plus one facial hair (ruling 14), on the shared head unless noted:

| Id | Accessory | Colour |
| --- | --- | --- |
| none | nothing | |
| freckles | freckles | fixed |
| blush | rosy cheeks | fixed |
| glasses-round | round glasses | fixed |
| glasses-square | square glasses | fixed |
| monocle | a monocle | fixed |
| stubble | stubble | hair |
| moustache | moustache | hair |
| beard-short | short beard | hair |
| beard-long | long beard to the chest (wizard) | hair |
| beard-braided | braided beard (dwarf) | hair |
| sideburns | sideburns | hair |
| earring | an earring | fixed |
| flower | a flower over the ear | fixed |
| scar | a small scar | fixed |
| eyepatch | an eyepatch | fixed |

## Open

- The skin tone lists per people: drafted in `src/content/skin-tones.json` (8 a people,
  data only), for the owner to judge on `bodies-skins.png`. Human and halfling run fair to
  deep (halflings warmer and rosier); wizard as human plus an ash grey; elf cooler and
  paler, fair to deep, plus a pale sage and a moon lilac; dwarf ruddy and earthy plus a
  stone grey.

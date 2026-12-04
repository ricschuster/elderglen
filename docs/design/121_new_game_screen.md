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
4. **Each people has its own height and build** inside the 16 by 32 cell (note 15 size):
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
- **Four fits for clothes:** tall and slim (elf), middle (human, wizard), short (halfling),
  short and broad (dwarf). A shirt or trousers is drawn once per fit, so four drawings, not
  ten. Female and male bodies of a fit share clothes; where a shape must differ (a skirt), it is
  its own piece, not a per-sex copy.
- **Proportions,** placeholder: middle as the current body; tall two rows longer in the legs
  and one column slimmer; short three rows shorter in the legs and torso; short and broad as
  short, one column wider each side. Settled by drawing the ten idle frames side by side first.
- **Villagers use the same ten bodies.** The Brimmers of Hearthwell are halflings, so most
  of the village moves to the short body when the villagers move onto the shared body (the
  follow-up of #1056).
- Same sheet layout as note 15: four walk frames, rows down, right and up, left mirrored.

## The look parts (placeholder counts, note 07)

Each part is a layer on one ramp, recoloured by the game (note 15, #1056):

| Part | First build | Colour |
| --- | --- | --- |
| People and body | 5 peoples by 2 | skin slider |
| Hairstyles | 24 | hair hue, saturation and value sliders |
| Eyes | 1 shape, coloured | eye colour slider |
| Accessories | 12 (glasses, beards, freckles, earrings, a flower) | some take the hair colour, the rest fixed |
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

Nothing yet.

## Open

- Changing the look later. Stardew lets the player change it at a shrine in the wizard's
  tower (from memory, not checked). Ours: a mirror in the house, the witch, or not at all.
- The exact hairstyle and accessory lists, and the art order (a large set is many packages).
- Who writes the people and favourite thing lines, and how many.
- Whether skin colour is a free slider or a list of tones per people.

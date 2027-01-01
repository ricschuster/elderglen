# 170 Art for hats, shirts and trousers

Status: settled by the owner 2027-01-01, all hats, shirts, trousers and skirts drawn and in the game. Goes with note 169, which makes each piece a backpack item.

## Rulings

1. **Own pictures:** the 58 proper hats each get their own shape, and the 13 shirts and 8 pairs of trousers each their own cut or
   pattern. The 30 villagers' ribbons and ties share one ribbon shape, each in its own colour.
2. **Two pictures each:** worn on the farmer, and an icon for the backpack, chest and dresser.
3. **A look first:** four hats, two shirts and one pair of trousers, before the rest are drawn.

## What the study showed

From the owner's saved Hats and Tailoring pages and player menu picture (`docs/reference/stardew/`, studied for shape and size only,
nothing copied or committed, ADR 0002):

- **Hats differ in outline.** Brim width, crown height and what sticks out tell them apart, even in one colour. Most are wider than the
  head, with a dark outline and two or three shades.
- **Shirts share one outline and differ inside it:** stripes, collars, buttons, braces, a belt line, a badge, short or long sleeves. At this
  size two or three strong marks read, and fine detail does not.
- **Icons** show the piece alone, from the front, filling most of the slot.

## How ours are drawn

- On the ten bodies, in the four directions and the walk steps, like the clothes now. One drawing of a hat is placed on each body's
  head, and changed only where a head needs it (elf ears, a dwarf's or halfling's head).
- Hair under a hat is trimmed by the hat's own shape (`hairUnderHat`).
- Dye must still work: the cloth is drawn in one ramp that takes the piece's colour, and trim keeps its own colours.
- Our own designs, from our names and people. Each set gets the shape pass and an independent review.

## First pieces

Wide Leather Hat, Tricorn, Jester's Cap, Lantern Hood; Stripe Shirt, Rose Vest; Cream Breeches.

## The owner's look, 2027-01-01

- **Style approved** for the rest, and the lantern idea liked. Hat size "is right".
- **To fix:** the Lantern Hood is very big and plain from behind; the Stripe Shirt is busy from the side at game size.
- **Next session, hat size:** show a range of sizes side by side, on the farmer and at game size, for the owner to judge. Do this before
  drawing more hats.
- **Skirts, settled 2027-01-01 (Stardew):** shirts end at the waist on every body. Skirts are pieces for the trousers slot that anyone can
  wear. A farmer with a skirt today gets a plain one, old saves too, so they look the same. To draw: the shirts of those bodies again
  (the two new ones too) and a few skirts.
- **Still to do for these seven:** the independent review, long hair under the hats, and a look at the other five bodies.

Wiring, anchors and the work estimate: `art-source/README.md`, `art-source/people/hats/hats.json`.

## Built, 2027-01-01

- **Drawn:** all 13 shirts, all 8 trousers, four skirts (plain, pleated, long, apron) and the four first hats, each with an icon, on all ten
  bodies. Shirts end at the waist. The Lantern Hood is smaller with marks on its back; the Stripe Shirt is calm from the side.
- **Independent review** done and its nine must-fix items fixed: mostly trims that blinked in the walk steps.
- **In the game:** a piece with its own picture is drawn with it, worn and as an icon, on the farmer, other players, the mirror, the Pack,
  the dresser and tool swings (`src/core/wearpic.ts`, `src/scenes/art-hats.ts`). A dye shows
  the same colour everywhere. A new piece needs only its picture: `python3 scripts/art/export_glimpse.py wear`.
- **Hat size, settled by the owner 2027-01-01: B, "a little smaller", for all hats** (`hat-sizes.png`). All 58 hat pictures are
  drawn at B and reviewed. The 30 heart ribbons and the Parade Ribbon share one ribbon picture, each in its own colour. More hats: a
  `hats_set_<name>.py` beside `art-source/people/hats-first.py`.
- **Skirts** are sewn from kale (plain), poppy (pleated), cornflower (long) and pumpkin (apron). A new farmer on a skirt body starts in a
  Plain Skirt in the shirt colour; old saves and saved guests get one once. The legs under a skirt keep the creator's trousers colour.
  Villagers are drawn as before.
- **Left:** a tool swing in the Rose Vest shows rose sleeves; villagers' parade hats and the summit story's hats are still the shared shape.

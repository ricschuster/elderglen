# 170 Art for hats, shirts and trousers

Status: settled by the owner 2027-01-01, first pieces being drawn. Goes with note 169, which makes each piece a backpack item.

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

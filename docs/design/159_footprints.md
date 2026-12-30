# Footprints that fade

Status: settled by the owner on 2026-12-30.

The winter roads had boot prints painted into the ground. They were there before anyone walked, never faded, and the player left
none, so they are taken out (note 127). Prints now come from walking.

Stardew: prints that show where the player walks and fade, as the owner recalls it (note 120, "Footprints"; unchecked).

## Rules

- **Who (owner):** anyone who walks: the farmer, other players, villagers, farm animals, the pet and the horse.
- **They must fade (owner).** A print is full for about 5 seconds, then fades evenly and is gone after about 15. Both numbers are
  placeholders, inside the owner's 10 to 20 seconds.
- **Where (owner):** snow, and the snow covered winter roads and village square. Not on bridges, piers, floors, tilled soil or
  water. Sand can come later.
- **Only for looks:** nothing is saved or sent over the network. Each screen makes prints from the walkers it draws. Leaving the
  map clears them.

## The look

- **People:** one boot at a time, left and right of the line they walk, about 11 pixels apart. A small sole and heel, 3 pixels
  wide or less, turned the way they walk.
- **Horse and farm animals:** small round marks in pairs. **Pet and hens:** a dot or two, smaller still.
- **Colour:** the blue grey of trodden snow, one step darker than the ground it lies on, so it shows on open snow and on the
  road, by day and at night. No outline and no black.
- Flat on the ground: under every standing thing and its shadow, and under the night wash.
- A walker who stands still, or is moved by a door, a warp or a scene, leaves nothing. A jump in place starts a new trail.

## Limits

- One shared pool of prints with a fixed top number; the oldest goes first. Nothing is made anew for each step.
- A full village on a festival day must cost no frame time that can be noticed.

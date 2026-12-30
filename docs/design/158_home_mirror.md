# The home mirror

The owner decided this on 2026-12-30: there is a mirror at home, it is free, and it changes
the player's look at any time. Stardew's wizard tower sells a look change for 500g (from
memory, unchecked); ours is at home and costs nothing.

## What it changes

Hair colour, hairstyle (note 150) and eye colour. Nothing else: hats and clothes stay in the
hat box, and the name, body and skin stay as chosen on the new game screen (note 121).

## Using it

Action or a tap on the mirror opens a panel:

- the farmer, large, showing each change at once;
- the hairstyle stepper;
- hair and eye colour, each opening the large colour picker of the new game screen;
- **Done** keeps the look; **Cancel**, Escape or Back puts the old one back.

The world changes only on Done.

## The piece

- A wall piece, one tile wide, in oak with a brass crest and a light glass. It is not a window.
- Every home has one from the first day: the farmhouse and each cabin.
- It moves like any furniture (the axe or pickaxe takes it up). It is never sold, shipped,
  given away or thrown away, and no shop or catalog lists it.
- An old save gets one once, on a free stretch of back wall with clear floor below, nearest
  the start room's own spot. Nothing of the player's is moved. With no such spot it comes by
  letter, which waits in the mailbox until the pack has room.
- A flag per home (`mirror-<owner>`) says it has been given, so lifting it never makes another.

## Shared games

Each player has their own hair and eyes. The host's are the farm's `look`; a guest's are kept
on their player record (`face`), and start as the host's. The change travels as the
`mirror-face` intent, which the host checks (two hex colours and a known hairstyle) before
anyone applies it. Other players' figures are painted with their own hair and eyes, so the
slot tint moves from the figure to the name.

## Built

- **2026-12-30:** as above (`src/core/mirror.ts`, `src/scenes/MirrorScene.ts`, the art in
  `art-source/furniture/human/home-mirror-0.png`). The picture waits on the owner's look.

# 169 Hats and clothes are items

Status: direction set by the owner 2027-01-01 ("we should have hats and clothes be 'normal' backpack items. They can be
put in a chest or dresser"). All settled the same day. Being built. Replaces the wardrobe of notes 10 and 96.

## Why

Hats, shirts and trousers go into a list of their own that only the hat slot in the Pack opens. A player who wins a hat
looks in the backpack and does not find it. Rings and boots are backpack items already, so the same slots work in two ways.
No note gives a reason for the list: it was the simple first step of 2026-11-07. Note 10 itself planned clothes as items.

## How it works

Stardew's ways here are from memory, not checked.

1. **Items.** Every hat, shirt and pair of trousers is a backpack item of one to a slot. It goes in the backpack, a chest, a
   dresser or a slot on the farmer. It can be dropped and, in a shared game, picked up by another player. Two of a kind are
   allowed (Stardew).
2. **Wearing.** Pick it up and press its slot beside the farmer in the Pack; what was worn comes into the hand. Press a worn
   piece with an empty hand to take it off. The same as rings and boots, and as bait on a rod (note 168).
3. **Getting one.** A prize, gift, purchase or sewn piece goes into the backpack with the usual picture and name. With a full
   backpack it waits the way any other reward does, never lost.
4. **The dresser** holds only hats, clothes, rings and boots, as many as you like (Stardew). Its screen is today's Hats
   screen: the picture grid beside the farmer trying on the picked piece, with Wear, Take out and Put away.
5. **Dye stays with the piece**, so a red and a blue shirt of one cut are two items.
6. **Once-only rewards** look at a record of what the player has ever had, not at what they hold now. Losing a hat never
   gives the prize a second time, and the achievement badges stay lit.
7. **Selling and losing.** Hats and clothes cannot be sold. Trash asks first. A lost hat can be bought again from Cordelia.
8. **Old saves.** What is worn stays on. The rest goes into the dresser of ruling 10, and a guest's into their cabin's.
   Nothing is lost.
9. **The debug menu** gives the picked piece to the backpack, and keeps its Wear button.
10. **Every farm house starts with a dresser** (owner, 2027-01-01), on a free spot by the wall, and so does a guest's cabin. An old save
   gets one on the first free spot. It can be moved like other furniture, but not taken up while anything is in it.

## Build order

Items and the save with old saves moved over, tested. Then the Pack slots and every place that gives a hat. Then the
dresser and its screen. Then the shared game. It comes after note 168, since both change the Pack.

### Built

The rules (2027-01-01). Item ids are `hat:straw-boater`, and with a dye
`hat:straw-boater#210.500.800` (`src/core/hats.ts`). Giving, wearing and losing a piece is in `src/core/wear.ts`,
the dresser and the move from old saves in `src/core/dresser.ts`. A prize with no room in the pack comes by letter
the next morning; a purchase, a sewn piece or a hall hat is refused with nothing spent. Cordelia also sells back
lost hats that were never hers, at 1,000g where no price is set. The owner approved both (2027-01-01). In an old house with no room for a
dresser, the dresser comes by letter and the hats and clothes wait in the lost and found box at the village hall.
The save version is 5, so an older build refuses the save instead of dropping clothes.

The screens, the same day:

- **Pack:** the hat, shirt and trousers slots work as the ring and boots slots do: pick up and press or drag, or the Wear button. What
  comes off is in the hand, rings and boots too. The Pack no longer opens the Hats screen. Hover words are for the mouse only.
- **Dresser:** Action, a tap or Use opens it; an axe or pickaxe takes an empty one up. Two tabs, "In the dresser" and "Your things", beside
  the farmer trying the piece on. Guests too. The Hats key (H) opens the Pack now and the Hats button is gone; Rings, Achievements and
  Requests are linked from Collections.
- **Pictures:** hats and clothes have their own pack pictures, dye included, wherever an item is drawn.
- **Debug menu:** Enter gives the picked piece to the backpack; the Wear button stays.
- **Cordelia:** lost hats are listed after the achievement badges on her hat page. A guest's purchase goes through the host (`hat-buy`).
- **Guests:** a heart event a guest plays is sent as `heart-event`, checked and paid by the host, so its gift and its mark stay. Before, both
  were lost at the host's next update.

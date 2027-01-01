# 167 Visual screens

Status: built and reviewed, 2026-12-31 (rulings and packages below); waits on the owner's look.

The owner wants the text-heavy screens made visual (icons, pictures, slots, bars), the way the shops were in
[note 153](153_one_shop_screen.md). This note lists what can be reused, ranks every screen, and says what stays
as text. Rules of the game do not change.

The screenshots behind it come from `node art-source/build/visual-survey.mjs` (git-ignored, dev server running),
with contact sheets in `art-source/build/review/visual-survey-*.png`.

## Reusable pieces

All files are under `src/scenes/`.

| File | Function or class | What it does |
| --- | --- | --- |
| `ui-kit.ts` | `panel`, `inset`, `slot`, `button`, `tab`, `closeButton`, `nameplate` | The frames every screen is made of |
| `ui-kit.ts` | `portraitWell` | The framed well for a face or a picture |
| `ui-kit.ts` | `icon`, `tipBox`, `energyFrame` | A kit picture (coin, heart, weather), a tip box, a bar frame |
| `ui-items.ts` | `itemIcon` | An item's picture in a square of a given size |
| `ui-items.ts` | `itemCell` | A slot with an item, its count and its state |
| `ui-items.ts` | `itemRow` | One line: picture, name, words or buttons at the right |
| `item-grid.ts` | `CellGrid` | A grid of cells with keys and touch, silhouettes for the unfound |
| `item-grid.ts` | `detailPanel` | The panel beside a grid: big picture, text, need and have rows, a button |
| `CounterScene.ts` | `CounterScene`, `openCounter`, `CounterRow` | The one shop screen; a row can show goods with numbers |
| `backpack-grid.ts` | `BackpackGrid` | The whole backpack as a grid, faded where not wanted |
| `tooltip.ts` | `Tooltip` | The hover and hold box above or below a picture |
| `icon-fit.ts` | `fitIcon` | Fits any picture, square or not, into a box |
| `building-icon.ts` | `buildingIcon` | A small picture of a building from its map art |
| `carpenter-pictures.ts` | (module) | The carpenter's pictures of building work |
| `portrait.ts` | `addPortrait` | A villager's face, dark silhouette if unmet |
| `art-animal.ts` | `animalTexture` | The picture of one farm animal with its coat |
| `art-creatures.ts` | `creatureTexture` | The picture of a mine creature |
| `valley-map-draw.ts` | (module) | The drawn valley map with its places |
| `purse.ts` | `Purse` | The money plate with the coin |
| `pager.ts` | `Pager` | Back and More for long pages |
| `marks.ts` | `hearts`, `progressBar` | Drawn hearts and a bar with a number (see Kit API) |

## Ranking

Ordered by payoff: how much text a picture can take over, how often the player sees it, and how much is
already there. Size is S (rows of one screen), M (new layout) or L (new layout and new content).

| Scene | What is text now | What could carry it instead | Existing art or component to reuse | New art needed | Size | Text weight | After |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Journal | Goal steps, what is carried, what is missing, place and way, `[+]` and `[-]` marks | A goal card: picture of the goal, item slots with have and need, a small map with a pin, a tick box; one short line of words | `itemCell`, `detailPanel`, `valley-map-draw`, goal line pictures | Goal kind marks (fish, mine, visit) | L | high | low |
| Coop and Barn | "young chicken, 0/5 hearts, fine, hungry", long lines for feed, incubator, heater | One card an animal: picture, drawn hearts, hay and hand marks; egg slot with night pips | `animalTexture`, hearts, `slot` | Mood face, hungry and petted marks | M | high | gone (the room) |
| Animals (menu tab) | A list of "name (kind)", outline hearts, "not petted" | The same animal cards as a grid | As above | None beyond Coop and Barn | S | high | none |
| Furnace | "5 copper ore, 1 coal, 30 min (you have 25)" | Shop-style rows: bar picture, ore and coal pictures with numbers, a clock; a bar that fills while smelting | `itemRow`, `CounterRow.goods` drawing, progress bar | Small clock mark | S | high | low |
| Requests | "Gather 4 Wild grape", "640g. 2 days left." | Item picture and number, coin, day pips, the asker's face | `itemRow`, `addPortrait`, `icon` | None | S | high | none |
| Orders | Task sentences, "First time also: a mayonnaise machine" | A card: item picture with a count bar, reward pictures, day pips | `itemIcon`, `buildingIcon`, progress bar | None expected | S | high | low |
| Catalogue | 22 rows of furniture names, "0g", "(rug)" | A grid of furniture pictures with a detail panel | `CellGrid`, `detailPanel`, furniture icons | None | S | high | none |
| Hats (wardrobe) | A list of hat and clothing names with Wear | A grid of hats beside the farmer wearing the picked one | `CellGrid`, hat icons, the mirror's figure | Icons for worn clothes if any are missing | M | high | none |
| Achievements | "Pocketful (not yet) Earn 15,000g Hat: Clay Cap" | A grid of badges, each with its hat picture and a bar to the target | `CellGrid`, hat icons, progress bar | A mark for each kind of goal, or none | M | high | low |
| Wall list | "Pebbleback 0 of 30", "Hard Hat. In progress" | Creature picture, a bar with the count, the reward's picture | `creatureTexture`, `itemRow`, progress bar | None | S | high | low |
| Collections (missing lists) | Bundle names, creature names, friend names, "farming level 10" as dim rows | Bundle marks, creature silhouettes, faces, skill bars | `CellGrid`, `addPortrait`, `creatureTexture`, the hall's bundle marks | None expected | M | high | low |
| Equipment | "Slot 1: empty", "Boots: none", "Defense 0, resist 0 percent" | Ring and boot slots as in the Pack tab, pack rings as cells, shield mark with a number | Pack tab's slots, `itemCell`, `Tooltip` | Shield mark | S | medium | none |
| Morning report | One sentence a line, two of them with a picture | A picture on every line (crop, mail, building, animal, coin); short words | `itemIcon`, `buildingIcon`, `icon` | Withered crop mark | S | medium | low |
| Fishing panel | Cast and reel instructions, "Bait: none (B fits some...)", "Lures: no lure slot on this rod." | Rod, bait and lure slots; key caps or touch buttons; the instructions only until the first catch | `slot`, `itemIcon`, `Tooltip` | Key cap picture | S | medium | low, medium before the first catch |
| Skills (menu tab) | A paragraph on what raises each skill, "Farmhouse upgrade 3 of 3" | A mark on each bar, a tip for its sources and perks, house pictures | Tool and item icons, `Tooltip`, `buildingIcon` | Five skill marks (or reuse tools) | S | medium | none |
| Profession | Two cards with a name and one sentence | A large picture on each card: what it pays more for, plus a "+10%" | Item icons, `inset` | Emblems where no item fits | S | medium | low |
| Cave choice | Two paragraphs on bats and mushrooms | A picture of each cave, fruit or mushrooms, night pips | Item icons, cave art | Two small cave vignettes | S | medium | low |
| Carpenter, building work | Tiny building marks, "380 wood, 118 stone short", "Move the coop" | A larger picture of the picked building in the middle band | `carpenter-pictures`, `buildingIcon`, shop screen | None expected | S | medium | low |
| Harvest Showing table (Festival) | "Copper ore, 0 on the table, 25 in pack", Add, Take back | Nine table slots above the backpack grid; click to move; a star score | `BackpackGrid`, `slot` | Table backdrop (optional) | M | medium | low |
| Tailor | "Nothing in your pack fits the spool", text choices | Feed and spool slots, a picture of what comes out, the backpack faded | `BackpackGrid`, `slot`, `itemIcon` | Sewing machine picture | M | medium | none |
| Special Items (menu tab) | Name and sentence for each keepsake | A grid of keepsake pictures with a detail panel | `CellGrid`, `detailPanel` | One icon a keepsake without one | S | medium | low |
| Cake | Dish names (judged from code), an empty line | Dish slots and the table | `itemCell`, `BackpackGrid` | None | S | medium | low |
| Cart | Three stop names | Stops picked on the valley map | `valley-map-draw` | None | S | low | none |
| Lift | "Floor 5" rows | A shaft with floor plates and each band's rock | `slot`, mine tiles | None | S | low | none |
| Mend | "It takes 300 wood. You have 120." | Wood slot with a bar, a bridge picture | `itemCell`, progress bar | None | S | low | none |
| Bed | Forecast as words | The weather picture beside the line | `icon` | None | S | low | none |
| Pack offer | "24 things instead of 12" in a question box | A picture of the two backpacks | `slot` | Big backpack picture | S | low | none |
| Lost and found | Rows of names (judged from code) | `itemRow` with pictures | `itemRow` | None | S | low | none |
| Ledger | Sentences on joined ledgers | Two faces and a coin | `addPortrait`, `Purse` | None | S | low | low |
| Pond | "3 of 3 fish", "Empty the pond" sentence | Already slots and pictures; the wanted item could be a slot | `itemCell` | None | S | low | low |
| Shipping summary | Lines of goods (already rows with pictures) | A grid with counts and a counting total | `itemCell`, `Purse` | None | S | low | none |
| Shipping bin | Price line under the grid | Coin and number on the picked slot | `Tooltip` | None | S | low | none |
| Chest | A long key help line | Shorter line, the rest in a help card | `helpCard` | None | S | low | none |
| Hall | Bundle description | Already visual | `CellGrid` | None | S | low | low |
| Crafting and Cooking | One line about the thing | Already visual | `CellGrid`, `detailPanel` | None | S | low | low |
| Shop, Smith, Smithy, Keeper, Trainer, Ring, Market, Fair, Counter | "damage 3", "Join first", one line about the thing | Already note 153; stats could be a mark and a number | `CounterScene` | Damage and defense marks | S | low | low |
| Collections (shipped, gallery) | Name and "Not shipped yet." | Already visual | `CellGrid` | None | S | low | low |
| Social (menu tab) | Birthday, relation word, gift log | Faces and hearts are there; gift log as item cells with a taste face | `itemCell`, `addPortrait` | Taste faces | S | low | low |
| Guide | Entry text | Already has pictures; leave the words | `itemIcon` | None | S | low | medium (entries are text) |
| Map (menu tab) | Place description and goal | Already a picture | `valley-map-draw` | None | S | low | low |
| Glass | One forecast line | Already visual | `icon` | None | S | low | low |
| Mirror | Hairstyle name | Already visual | (none) | None | S | low | none |
| Saves | Farm, date, money, playtime | A season mark and coin in the card | `icon` | None | S | low | low |
| Farm HUD: goal line, news feed, tooltip | Short goal, gain lines, item text | Already pictures; long warnings in the feed could be shorter | (none) | None | S | low | low |
| Farm HUD: prompt and tracker | A short prompt; forage arrows (judged from code) | A key cap or use mark in the prompt | `itemIcon` | Key cap picture | S | low | none |

`Menu` is only the tab frame and is already icons. `Counter` is the shop screen itself.

## Every screen: the key help line

Most screens end with a line such as "Arrows: move Enter: craft Esc: close". It is a lot of the small text in the
game. Key cap pictures, or showing it only after a key is pressed, would cut it everywhere at once. This needs an
owner ruling, so no row above counts on it.

## Leave as text

| What | Why |
| --- | --- |
| Dialogue, heart events, greetings, `Greencoat`, `ChildAsk` | Owner ruling: dialogue stays as it is, clear plain text |
| Letters (`Mail`) | A letter is writing; only an attached gift would take a picture |
| Lore shelf (`Lore`) | The pages are the content |
| Guide entry text | It is the place where the player goes to read |
| `Options`, `Saves` buttons, Exit, Yes and No questions | Plain words are safest for settings and anything that cannot be undone |
| Item descriptions in tooltips and detail panels | Read only when asked for |
| `Shrine` | One line under a picture |
| Witch test, Debug, Gallery art viewer | Not for players, or not part of this survey |

### What stays as words after the build

"After" in the table: *none* is titles, names and button words only; *low* is a line or two.

| Words | Why they stay |
| --- | --- |
| The one or two lines on a goal, a building job, a profession and a recipe | A picture says what, not how or for how long |
| Why a row is refused ("Rabbits need the deluxe coop", "Take a weapon first") | Greyed without a reason was a finding in play (note 148) |
| The answer line at a screen's foot ("You took the request.") | It is the reply to a press, one line, and gone or replaced by the next |
| Fishing how-to, until the first catch | Teaches a new player; key caps after that |
| A keeper's greeting in the shops | Dialogue |
| Numbers with no mark: immunity in percent on Rings and boots, "Points" at the Showing | No picture says them without words; words on hover |
| Everything under "Leave as text" | Owner ruling |

## Not shot

The survey could not show the shipping summary with goods in it, the Cake table with a dish, the farm prompt with
the tracker's arrows, or Lost and found with things in it. Those rows are judged from the code.

## Open choices for the owner

1. **Order of work.** Recommended: first a package of the shared bar and hearts with the small high rows (Furnace,
   Requests, Orders, Wall list, Catalogue), then the animal cards, the wardrobe and achievements grids, and the
   Journal last with its own note.
2. **The key help line.** Keep, key caps, or hide until a key is used. What Stardew does: its menus show no such
   line (from memory, not checked).
3. **The Journal.** Goal cards with slots and a map, or keep the text list and only add pictures. What Stardew
   does: its journal is a text list of quests (from memory, not checked).
4. **Grids or rows** for the catalogue, wardrobe and achievements. Recommended: grids with a detail panel, as
   crafting has. What Stardew does: its catalogue is shop rows, its achievements a grid of icons (from memory,
   not checked).
5. **New art.** Whether the small marks (mood, hungry, shield, damage, clock, key cap) are drawn as one set.

## Owner rulings (2026-12-31)

1. **Journal:** goal cards. A list with a picture each at the left; at the right the picked goal with item slots (have and
   need), the reward, a small map with a pin and one line of words.
2. **Hats, catalogue, achievements:** picture grids with a detail panel. Hats also show the farmer wearing the pick.
3. **Key help:** small drawn key caps with a mark or one word, shown only while the keyboard is in use; gone for mouse and touch.
4. **Meaning:** a picture and a number only. The words show on hover, on a held finger and on the cell the keys are on.
5. **Coop and barn (Stardew):** no list screen. The player works with the animals and the things in the room.
6. **The new marks** are drawn as one set without a stop for the owner, who looks at everything at the end.
7. **Scope:** the high and medium rows, and the low ones where it is cheap.
8. **Also pictures:** options (one beside each group), saves (farmer, season, coin on each card) and guide (more pictures,
   shorter words). Dialogue, letters, lore, yes and no questions and item descriptions stay words.

## Coop and barn: the room (settled by Claude under ruling 5)

| Thing in the room | A click or the use key does |
| --- | --- |
| An animal, not yet petted today | Pets it: the heart puff and its sound, as on the farm |
| An animal, petted already | Opens its small card: picture, name, drawn hearts, mood face, fed mark, and a Name button. Nothing else |
| An animal with something to collect by tool | The tool works as today |
| The feeding bench | Holding hay, or with hay in the pack: lays one hay a press (Stardew; owner, 2027-01-01), until the bench is full, also with fewer animals than places |
| The hopper (with a silo) | Takes hay out of the silo into the hand; holding hay, puts it in |
| The incubator (big coop) | Holding a fitting egg: puts it in. The egg is seen in it, and hovering tells the nights left |
| The heater | Placed and picked up as a thing in the room, like other placed goods |

- A hungry animal, and one not petted, shows no mark over its head; the card and the Animals tab say it.
- **No rule changes:** what feeding, petting, warmth and hatching do, and their numbers, stay. Guests can do what they can today.
- Whatever the old bench screen did must have a place in the room before that screen is removed.

## The set of marks

One sheet of 16x16 pictures in the look of the kit: `clock`, `day` (a day pip, full and empty), `fed`, `hungry`, `petted`,
`unpetted`, `mood-good`, `mood-fine`, `mood-low`, `shield`, `damage`, `tick`, `pin`, `fish`, `mine`, `visit`, `skill-farming`,
`skill-foraging`, `skill-mining`, `skill-fishing`, `skill-combat`, `withered`, `sound`, `screen`, `controls`, `game`, `players`,
and the key caps `key` (blank, for a letter), `key-wide` (blank, 32x16), `key-arrows`, `key-enter`, `key-esc`, `key-space`.
Added later: `key-updown`, `key-leftright`, `letter`, `letter-open`, `resist`, `move`, `take-down`.

## Work packages

| Package | What |
| --- | --- |
| V1 | Kit: drawn hearts, progress bar, a mark with its words on hover, day pips, key caps in place of `hintLine` |
| V2 | The set of marks |
| V3 | Coop and barn: the room |
| V4 | Furnace, wall list, requests, orders |
| V5 | Catalogue, hats, achievements |
| V6 | Journal |
| V7 | Menu tabs: animals, skills, equipment, special items |
| V8 | Collections (missing lists), profession, cave choice, cake |
| V9 | Fishing panel, morning report, the prompt on the farm |
| V10 | Tailor, Harvest Showing table |
| V11 | Low rows: lift, bed, mend, cart, lost and found, chest, ledger, pack offer, shipping summary, carpenter picture, damage and defense in the shops |
| V12 | Options, saves, guide |
| V13 | An independent review of every screen against this note, and fixes |

## Kit API

In `src/scenes/marks.ts` unless said. Coordinates are the scene's own, `x`, `y` the left top. Each drawing helper
returns `{ objects, width, destroy() }`; add `objects` to your own list if the screen redraws.

| Function | What, and an example |
| --- | --- |
| `hearts(scene, x, y, filled, total, { unit, slots, part, words })` | Drawn hearts, grey past `total` up to `slots`: `hearts(this, 48, 90, 3, 5, { words: "3 of 5 hearts" })` |
| `progressBar(scene, x, y, w, value, max, { label, h })` | A bar in a well, 20 high; `label` true or words; `.set(value, max)`: `progressBar(this, 48, 120, 400, 7, 30, { label: true })` |
| `mark(scene, x, y, name, words, size)` | A picture from the marks sheet with words, size 32 (16, 32, 48, 64): `mark(this, 48, 150, "hungry", "Hungry")` |
| `tipOn(object, words, { bounds })` | Words for any object on hover and held finger; call `.focus(on)` for the key cursor: `tipOn(cell.hit, "Copper bar").focus(true)` |
| `daysNumber(scene, x, mid, left)` (`row-bits.ts`) | A day mark and the number of days left, words on hover: `daysNumber(this, 48, 190, 2)` |
| `itemNeed(scene, x, y, item, have, need, size)` | Item cell with `have/need` under it (`size` + 24 high), faded when short: `itemNeed(this, 48, 230, "wood", 120, 300)` |
| `hintLine(scene, "Arrows: move   Esc: close", at)` (`panel.ts`) | Key caps for the keys; `at` is `{ x, y, centre, maxWidth }`; returns a `KeyHelp` with `setText` |
| `markImage(scene, x, y, name, size)` (`keyhelp.ts`) | The bare picture, centred, no words |
| `keyboardLast()`, `onInputMode(fn)` (`input-mode.ts`) | Whether the keyboard was the last input, and word of a change |

- Names are `MarkName` (`src/core/marks.ts`, which also has `parseHint` and `barFill`).
- A thing with words lets presses through: a picture inside a row that acts on a tap still lets the row be tapped. Make
  it after the row's own parts. Only an object that was already interactive (a cell) keeps its presses.
- A row can check `heldForWords(pointer)` in its `pointerup` and do nothing when the finger was held to read words.
- The words of a focused thing show only while the keyboard is in use.
- A help line is written for keys as before, parts two spaces apart. Parts and alternatives about tapping, clicking,
  dragging or the wheel are dropped; a part with no key stays as plain words.

## Built

**V2, the set of marks (2026-12-31).** 34 pictures in `art/ui/marks.png` with `marks.json`, every name also a texture
key; 32 by 16 cells, each picture's own size in `sizes`. `day` is two pictures, `day-full` and `day-empty`. The sources are
`art-source/ui/mark-<name>.png` (edit them with px), written out by `marks_art()` in `scripts/art/export_glimpse.py`.
Fed is a heaped bowl and hungry an empty one; petted is a hand with a full heart and unpetted a pale hand with a hollow
one; the three moods differ in mouth and eyes, not only in colour. A letter fits the caps' flat face, pixel rows 2 to 11.

**V1, the shared kit (2026-12-31).** The pieces under "Kit API"; Social and Skills use the hearts and the bar. Every
written help line, the centred "Enter: yes   Esc: no" ones and the Journal foot are now key caps.

**V3, the coop and barn room (2026-12-31).** `CoopScene` and `BarnScene` are gone. What a press on each thing does and says
is one plan in `src/core/animal-room.ts` (`roomPress`, `roomTip`), sent as the intent `animal-room`, so a guest does the same.
Pack hay goes on the bench first, then the silo's; the hopper hands out what the bench still has room for; goods lying
on the bench are taken there. The heater stands on any free floor tile, blocks the way and keeps its place in the save
(`heaterSpots`); its picture is new. The card is `drawAnimalCard` in `src/scenes/animal-card.ts`, for the Animals tab too.
Playtest: `scripts/playtest/animal-room.mjs` (mouse and touch).

**Hay one at a time (owner, 2027-01-01).** Hay now lies on the bench (`AnimalsState.bench`, saved) until night, when each
animal that is in and has not grazed eats one; the rest stays for the next day. A bench holds one hay for each place
(coop 4, barn 6), or one for each animal the building houses when that is more, so a big coop's four places hold eight.
The auto-feeder and the spouse lay only what is missing, from the silo. Taking the building down gives the hay back.

**V4, furnace, wall list, requests, orders (2026-12-31).** Picture rows through a new `Row.draw` hook of `Menu`
(`panel.ts`), which also leaves a held finger's release alone. The furnace's first row fills a bar; the wall list shows the
creature (dark until one is beaten), a count bar and the reward; requests show the thing, the coin, day pips and the
progress; an order is a card with a count bar, the pay, a first-time machine and its days (a number past a week). Board
requests and order posters are not villagers, so no face is shown.

**V7, menu tabs and equipment (2026-12-31).** Animals: the small card (`ANIMAL_CARD_SMALL`), six a page, arrows show
a card's words. Skills: a mark, level and bar a skill, what it gives on the mark, a picture for each profession, and the
house, mine floor and elderfruit as picture and number. Rings and boots: slots and pack cells with the shield.
Special Items: a grid with a panel; the Furniture Catalog has a new icon (`icon-good-catalogue`).

**V6, the journal (2026-12-31).** `src/core/journal.ts` makes one kind of card for all four tabs (`JournalCard`: picture,
needs, rewards, place, progress, words), and `JournalScene` draws it; the old text lines are gone. A goal's picture and needs
are data in `goals.json`. The words are whole sentences that fit two lines; the rest is behind "More". Tab goes round a card's
pictures for their words. Projects lists every bundle, done ones ticked. A letter not read yet shows only that it waits in
the mailbox. New marks: `key-updown`, `key-leftright`, `letter`, `letter-open`.

**V8, collections, profession, cave, cake (2026-12-31).** Collections: the total and each category are bars; every
category opens as cells, bundles by their hall mark, slayer creatures, skills, elderfruit and faces with hearts (friends can
be looked at, though they still do not count). Profession: two cards with a picture, a number, the name and the sentence;
the badges and pictures are in `profession-badge.ts`. Cave choice: a slice of each cave from the cave art, and what it gives
as cells. Cake: dish cells over the backpack, pick and then put on the table.

**V5, catalogue, hats and achievements (2026-12-31).** All three are picture grids with a detail panel. The catalogue
has no coverings (they are not in its stock), so no swatches. The hat box has the farmer wearing the picked hat, a
tick on the worn one, and shirts and trousers behind a Clothes tab (Tab key). Achievements are hat badges, dark until
earned, with a coin on the ones for sale, a goal picture and a bar (`progress` in `achievements.ts`). Down from a grid
reaches the buttons under it (`link-row.ts`).

**V9, fishing, morning report, farm prompt (2026-12-31).** Fishing (replaced by note 168): slots for rod, bait and lures (only those the
rod has) with words on each; a click on the bait slot changes the bait, on a lure slot fits or takes off. The how-to
words show only before the first catch; then key caps at the foot. Report: `newsCard` in `src/core/report.ts` reads
each line (so a guest's words work too) into a picture and a few words; lines of one kind share a row, the whole line
is on hover and Tab. The farm prompt draws the Action key as a key cap.

**V10, tailor and Showing table (2026-12-31).** Sewing: feed, spool and result slots over the backpack, with the
sewing table from the Hatter's art; a click places an item, a click on a slot takes it back. Dye: worn pieces, a
preview, three colour bars, six pot slots (filled by themselves, or picked from the pack). Showing: nine table places
over the backpack, kinds and value as marks with words. `slot-cursor.ts` is the key cursor both share.

**V11b, the nearly visual screens (2026-12-31).** Damage and defense are a mark and a number on the shop row and under
the list (`CounterRow.stats`); immunity has no mark and stays in words, and item tooltips had no such numbers. Building
work shows three rows and a band with the picked building's larger picture; work under way has day pips. The chest's long
help line is key caps and a Help card (H). Bin: coin and number. Shipped: cells with coin sums and the purse plate. Pond:
the wanted item with its count. Social: birthday as season picture and day, gift log as cells with faces (a heart for
loved). Pack and Gallery say how to tap and drag while a pointer is in use (`pointerLine` in `marks.ts`).

**V11a, small screens (2026-12-31).** Lift: a plate a floor, two lines a band with its ore rocks, unreached floors
empty, a pin on the deepest, where the cursor starts. Bed: tomorrow's weather picture. Mend: a wood cell with have and
need (the footbridge is tiles only, so it has no picture). Cart: the stops as buttons on the valley map. Lost and found:
item cells and one button. Ledger: you, the fee's coin and the other one, the sentence on hover. Pack offer: both
backpacks as slot blocks over the keeper's question.

**V13a, review fixes (2026-12-31).** Achievement badges show the goal's picture with a small number where two goals
share one, faded until earned; the hat stays in the panel and money is the purse plate (the shipping goals had named
a missing item). Morning report words are plain, and a test feeds every line core can write. Fishing buttons follow
the words and the caps stand inside the frame. Orders days are one mark and a number, furnace counts stand beside the
cells, pack words on Rings and boots open under the cell, the skill title has words, profession card numbers are tested
against the rules.

**V13c, the independent review (2026-12-31).** Every screen was shot again (`visual-final-*.png`). In the shops the line of
words and the key caps share one place at the foot: a said line hides the caps until the next move. Damage and defense are a
mark on the row and words under the list. Show tokens have a rosette (`mark-token`). Hats are cut to their own box wherever a
row shows one. Days left are one day mark and a number on the orders, the requests and the journal (`daysNumber` in
`row-bits.ts`). Greencoat's news and the question about a child use the dialogue box. Each collection has a picture on its
row; the mend question shows the broken bridge. The heater's picture was judged beside the room's art and kept.

**V13b, touch and guests (2026-12-31).** `visual-screens.mjs` works each new screen with a finger and
`visual-screens-two.mjs` as a guest. A held finger on a Cake Day dish, a sewing slot or a Showing place no longer
acts (`onTap` in `marks.ts`). A guest's rings and boots now stay on: wearing goes through the host (intent `equip`),
on the rings screen and in the Pack tab.

**Leftovers (2027-01-01).** Resistance is a struck drop (`resist`) beside the number on Rings and boots. A carpenter row
that moves a building wears a `move` arrow over its picture and one that takes it down or demolishes it a red cross
(`take-down`, through `Row.badge`). Each how-to page and place in the Guide has a picture of its own. The Pack's
"backpack ends here" line is put away while a tooltip covers it (`Tooltip.avoid`).

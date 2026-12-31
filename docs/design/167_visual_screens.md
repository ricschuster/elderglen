# 167 Visual screens

Status: survey, 2026-12-31. Nothing here is built or ruled yet.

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
| `InfoTabs.ts` | `SocialScene.drawHearts` | Drawn hearts; private today, to be moved into the kit |

Two small pieces are missing and are asked for by many rows below: a shared **progress bar with a number**
(Skills draws its own) and shared **drawn hearts**.

## Ranking

Ordered by payoff: how much text a picture can take over, how often the player sees it, and how much is
already there. Size is S (rows of one screen), M (new layout) or L (new layout and new content).

| Scene | What is text now | What could carry it instead | Existing art or component to reuse | New art needed | Size | Text weight |
| --- | --- | --- | --- | --- | --- | --- |
| Journal | Goal steps, what is carried, what is missing, place and way, `[+]` and `[-]` marks | A goal card: picture of the goal, item slots with have and need, a small map with a pin, a tick box; one short line of words | `itemCell`, `detailPanel`, `valley-map-draw`, goal line pictures | Goal kind marks (fish, mine, visit) | L | high |
| Coop and Barn | "young chicken, 0/5 hearts, fine, hungry", long lines for feed, incubator, heater | One card an animal: picture, drawn hearts, hay and hand marks; egg slot with night pips | `animalTexture`, hearts, `slot` | Mood face, hungry and petted marks | M | high |
| Animals (menu tab) | A list of "name (kind)", outline hearts, "not petted" | The same animal cards as a grid | As above | None beyond Coop and Barn | S | high |
| Furnace | "5 copper ore, 1 coal, 30 min (you have 25)" | Shop-style rows: bar picture, ore and coal pictures with numbers, a clock; a bar that fills while smelting | `itemRow`, `CounterRow.goods` drawing, progress bar | Small clock mark | S | high |
| Requests | "Gather 4 Wild grape", "640g. 2 days left." | Item picture and number, coin, day pips, the asker's face | `itemRow`, `addPortrait`, `icon` | None | S | high |
| Orders | Task sentences, "First time also: a mayonnaise machine" | A card: item picture with a count bar, reward pictures, day pips | `itemIcon`, `buildingIcon`, progress bar | None expected | S | high |
| Catalogue | 22 rows of furniture names, "0g", "(rug)" | A grid of furniture pictures with a detail panel | `CellGrid`, `detailPanel`, furniture icons | None | S | high |
| Hats (wardrobe) | A list of hat and clothing names with Wear | A grid of hats beside the farmer wearing the picked one | `CellGrid`, hat icons, the mirror's figure | Icons for worn clothes if any are missing | M | high |
| Achievements | "Pocketful (not yet) Earn 15,000g Hat: Clay Cap" | A grid of badges, each with its hat picture and a bar to the target | `CellGrid`, hat icons, progress bar | A mark for each kind of goal, or none | M | high |
| Wall list | "Pebbleback 0 of 30", "Hard Hat. In progress" | Creature picture, a bar with the count, the reward's picture | `creatureTexture`, `itemRow`, progress bar | None | S | high |
| Collections (missing lists) | Bundle names, creature names, friend names, "farming level 10" as dim rows | Bundle marks, creature silhouettes, faces, skill bars | `CellGrid`, `addPortrait`, `creatureTexture`, the hall's bundle marks | None expected | M | high |
| Equipment | "Slot 1: empty", "Boots: none", "Defense 0, resist 0 percent" | Ring and boot slots as in the Pack tab, pack rings as cells, shield mark with a number | Pack tab's slots, `itemCell`, `Tooltip` | Shield mark | S | medium |
| Morning report | One sentence a line, two of them with a picture | A picture on every line (crop, mail, building, animal, coin); short words | `itemIcon`, `buildingIcon`, `icon` | Withered crop mark | S | medium |
| Fishing panel | Cast and reel instructions, "Bait: none (B fits some...)", "Lures: no lure slot on this rod." | Rod, bait and lure slots; key caps or touch buttons; the instructions only until the first catch | `slot`, `itemIcon`, `Tooltip` | Key cap picture | S | medium |
| Skills (menu tab) | A paragraph on what raises each skill, "Farmhouse upgrade 3 of 3" | A mark on each bar, a tip for its sources and perks, house pictures | Tool and item icons, `Tooltip`, `buildingIcon` | Five skill marks (or reuse tools) | S | medium |
| Profession | Two cards with a name and one sentence | A large picture on each card: what it pays more for, plus a "+10%" | Item icons, `inset` | Emblems where no item fits | S | medium |
| Cave choice | Two paragraphs on bats and mushrooms | A picture of each cave, fruit or mushrooms, night pips | Item icons, cave art | Two small cave vignettes | S | medium |
| Carpenter, building work | Tiny building marks, "380 wood, 118 stone short", "Move the coop" | A larger picture of the picked building in the middle band | `carpenter-pictures`, `buildingIcon`, shop screen | None expected | S | medium |
| Harvest Showing table (Festival) | "Copper ore, 0 on the table, 25 in pack", Add, Take back | Nine table slots above the backpack grid; click to move; a star score | `BackpackGrid`, `slot` | Table backdrop (optional) | M | medium |
| Tailor | "Nothing in your pack fits the spool", text choices | Feed and spool slots, a picture of what comes out, the backpack faded | `BackpackGrid`, `slot`, `itemIcon` | Sewing machine picture | M | medium |
| Special Items (menu tab) | Name and sentence for each keepsake | A grid of keepsake pictures with a detail panel | `CellGrid`, `detailPanel` | One icon a keepsake without one | S | medium |
| Cake | Dish names (judged from code), an empty line | Dish slots and the table | `itemCell`, `BackpackGrid` | None | S | medium |
| Cart | Three stop names | Stops picked on the valley map | `valley-map-draw` | None | S | low |
| Lift | "Floor 5" rows | A shaft with floor plates and each band's rock | `slot`, mine tiles | None | S | low |
| Mend | "It takes 300 wood. You have 120." | Wood slot with a bar, a bridge picture | `itemCell`, progress bar | None | S | low |
| Bed | Forecast as words | The weather picture beside the line | `icon` | None | S | low |
| Pack offer | "24 things instead of 12" in a question box | A picture of the two backpacks | `slot` | Big backpack picture | S | low |
| Lost and found | Rows of names (judged from code) | `itemRow` with pictures | `itemRow` | None | S | low |
| Ledger | Sentences on joined ledgers | Two faces and a coin | `addPortrait`, `Purse` | None | S | low |
| Pond | "3 of 3 fish", "Empty the pond" sentence | Already slots and pictures; the wanted item could be a slot | `itemCell` | None | S | low |
| Shipping summary | Lines of goods (already rows with pictures) | A grid with counts and a counting total | `itemCell`, `Purse` | None | S | low |
| Shipping bin | Price line under the grid | Coin and number on the picked slot | `Tooltip` | None | S | low |
| Chest | A long key help line | Shorter line, the rest in a help card | `helpCard` | None | S | low |
| Hall | Bundle description | Already visual | `CellGrid` | None | S | low |
| Crafting and Cooking | One line about the thing | Already visual | `CellGrid`, `detailPanel` | None | S | low |
| Shop, Smith, Smithy, Keeper, Trainer, Ring, Market, Fair, Counter | "damage 3", "Join first", one line about the thing | Already note 153; stats could be a mark and a number | `CounterScene` | Damage and defense marks | S | low |
| Collections (shipped, gallery) | Name and "Not shipped yet." | Already visual | `CellGrid` | None | S | low |
| Social (menu tab) | Birthday, relation word, gift log | Faces and hearts are there; gift log as item cells with a taste face | `itemCell`, `addPortrait` | Taste faces | S | low |
| Guide | Entry text | Already has pictures; leave the words | `itemIcon` | None | S | low |
| Map (menu tab) | Place description and goal | Already a picture | `valley-map-draw` | None | S | low |
| Glass | One forecast line | Already visual | `icon` | None | S | low |
| Mirror | Hairstyle name | Already visual | (none) | None | S | low |
| Saves | Farm, date, money, playtime | A season mark and coin in the card | `icon` | None | S | low |
| Farm HUD: goal line, news feed, tooltip | Short goal, gain lines, item text | Already pictures; long warnings in the feed could be shorter | (none) | None | S | low |
| Farm HUD: prompt and tracker | A short prompt; forage arrows (judged from code) | A key cap or use mark in the prompt | `itemIcon` | Key cap picture | S | low |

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

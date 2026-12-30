# 24 Processing and cooking (draft)

Renamed 2026-12-30 (note 155): Crystalarium is now Crystal grower. Older entries below may
use the old names.

Status: draft. The machine rules, the kitchen and the recipe count were decided
with the owner on 2026-10-31 (answers to the open questions in the 2026-10-30b
handoff). Machine numbers, dish lists and prices are our draft and are
placeholders. Built 2026-11-07 (slice 1 build 7): the machine framework and five machines, the
charcoal kiln, preserves jar, bee house, keg and seed maker, with jam, pickles,
wine, juice, honey and mead (`src/core/machines.ts`, `processing.ts`,
`artisan.ts`). The machine bundles (4, 5, 9, 10, 12) are in the hall data and give their machine and recipe (2026-11-07, note 35). Built 2026-11-08 (animal goods): the cheese press, mayonnaise machine, loom and oil maker, with cheese, goat cheese, mayonnaise, duck mayonnaise, cloth, truffle oil and oil. The cheese press and loom come from bundles 11 and 21 or farming 6 and 7, the mayonnaise machine from farming 2 and the oil maker from farming 8 (sunflower oil waits for the crop). Cloth keeps wool quality (silver 25 percent, gold 50 percent for 2 cloth); moonwool has no machine yet. Numbers are in note 07. Built 2026-11-08 (cooking, first slice): a stove in the tier 1 house kitchen opens the cooking screen (`CookingScene`, `src/core/cooking.ts`, `dishes.ts`, `src/content/dishes.json`). Eight placeholder dishes from the pack, a locked recipe shows as ???, and recipes are learned at the start or a skill level. A dish is an item with energy and a sell price, eaten from the pack, and cooking calls `noteCooked`. Not built: the fridge, the cookout kit, buffs, friendship, mail, inn and cookbook recipe sources, fish dishes (no fish yet), the other 73 recipes and the ring 2 and 3 dishes. Built 2026-11-09 (#602): the cask and the dye vat (see "The cask and the dye vat, built" below). Built 2026-11-12 (#870): the crystalarium (see "Open"). Not built: fish smoker, flower honey, beer (no grain) and
the cask. Unchecked claims are SC-50 and SC-51. Stardew facts were checked against the
saved wiki pages Artisan Goods and Cooking, read only (ADR 0002). No text or
tables are copied, and the dish names below are ours.

## Why

Bundles 11, 12, 23, 25 and 27 already assume machines and cooked dishes
(`16_bundles.md`), and animals, mines and farm types lean on this note for
their goods (`23_animals.md`, `22_mines.md`, `32_farm_types.md`). Processing
turns raw goods into higher value goods over time, and cooking turns them into
food with energy and a buff. This note settles both before any code.

## Decided with the owner (2026-10-31)

- **Machines: the bundle gives the first, then the player can craft more.** The
  hall reward is the first machine and its recipe. More cost materials only, so
  a second keg needs no hall trip. This is how the furnace and the charcoal kiln
  already work (`22_mines.md`).
- **The cask is not in the first version.** It is the first machine to come
  back, for aged wine and cheese, with the farmhouse cellar.
- **The kitchen comes with the first farmhouse upgrade,** as in Stardew. A
  portable cookout kit at foraging level 3 cooks anywhere.
- **Mayonnaise machine and oil maker come from farming level recipes,** as in
  Stardew (level 2 and level 8). No bundle gives them.
- **Machine set: twelve.** The eight plus a seed maker, a dye vat, a fish
  smoker and a crystalarium. The duplicator is dropped, since Stardew has none.
  Bundle 27 gives the crystalarium in its place (`16_bundles.md`).
- **Craft costs use Stardew's lists,** with our own items swapped in for any we
  lack (jellies, earth crystal, oak resin and the like). Tuned in playtests.
- **The first farmhouse upgrade costs 10,000g and 450 wood,** takes 3 days and
  adds the kitchen, fridge and a bedroom, as in Stardew. Later upgrades are for
  the house note.
- **The inn kitchen sells a few recipes and dishes,** like Stardew's saloon (a
  permanent stock of about six dishes and a handful of cheap starter recipes).
- **A level 10 profession choice for every skill,** as in Stardew. One screen
  covers farming, foraging and the rest (`23_animals.md`, "Professions").
- **Recipe count: as many as Stardew has in total,** and spread across the
  rings. Each of ring 2 and ring 3 brings its own recipes. See "Dishes".

## Earlier recommendations that stand

These came from the 2026-10-30b handoff and were not contradicted:

- Eleven machines in the first version,
  one input and one batch each.
- Most goods ignore ingredient quality and sell for about 2 to 3 times the raw
  item. Cloth is the exception: better wool gives a better chance of 2 cloth.
- Wine is the best use of fruit and jam suits cheap fruit.
- One timed food buff at a time, and a separate drink slot.
- The Artisan profession adds 40 percent to machine goods, except oil and
  coffee. It needs the level 10 farming choice (`23_animals.md`, "Professions").
- Fertilizer is a farming feature and lives in `31_farm_growth.md`.

## Machines

Twelve machines (the four added are in the second table). Times are in game hours and placeholders. A machine runs
overnight and while the player is away, and the clock follows the game day
(`07_tuning_numbers.md`). The furnace is in `22_mines.md` and is not repeated.

| Machine | Input | Output | Time | Bundle that gives it |
| --- | --- | --- | --- | --- |
| Preserves jar | Fruit, or vegetable | Jam, or pickles | 3 to 4 days | 10, Quality Crops |
| Keg | Fruit, or vegetable, or grain, or honey | Wine, juice, beer, mead | 1 to 7 days | 12, Artisan Goods |
| Cheese press | Milk, or goat milk | Cheese, or goat cheese | 3 hours | 11, Animal Goods |
| Mayonnaise machine | Egg, or duck egg | Mayonnaise | 3 hours | None yet (see Open) |
| Loom | Wool | Cloth | 4 hours | 21, Weaver's |
| Oil maker | Truffle, or corn, or sunflower | Truffle oil, or oil | 1 hour to 2 days | None yet (see Open) |
| Bee house | None (produces) | Honey, or flower honey | 4 days | 9, Autumn Crops |
| Charcoal kiln | Wood | Coal | 1 hour | 5, Woodland, and 19, Smith's (`22_mines.md`) |

The four added machines:

| Machine | Input | Output | Time | First source |
| --- | --- | --- | --- | --- |
| Seed maker | A crop or forage item | Seeds of it | Short | Bundle 4, Winter Foraging |
| Dye vat | A flower or crop | Dye | Placeholder | Bundle 23, Dyer's |
| Fish smoker | A fish and coal | Smoked fish, worth double, quality kept | Placeholder | Riverside starts with it. Others craft it later. |
| Crystal grower | A gem or mineral | Another of the same | Placeholder, long | Bundle 27, Harvest Feast |

- Stardew's seed maker is a farming level 9 recipe (25 wood, 1 gold bar, 10
  coal). Its fish smoker recipe is bought at the fish shop for 10,000g and
  crafted from 10 hardwood and one each of three jellies (checked against the
  saved wiki pages, SC-20). Ours keep the bundle sources above and the costs
  stay placeholders.
- Mayonnaise machine and oil maker: farming level recipes, level 2 and level 8.
  Stardew's other machine unlocks are also farming levels (bee house 3, jar 4,
  cheese press 6, loom 7, keg 8), but ours come from bundles first as decided.
- **One input, one batch.** Put one item in and get one item out, as in Stardew.
  The tablet player never fills a queue.
- **Quality is ignored** for every good except cloth, which uses the wool's
  quality to raise the chance of 2 cloth.
- **Craft recipes** use wood, stone and bars from `22_mines.md`, as Stardew's
  lists do. Bars mean a copper or iron trip,
  so machine crafting follows the mines. The exact lists go in
  `07_tuning_numbers.md`.
- **Bee houses** keep their timer in winter but make no honey until spring (SC-50), and flowers in range change the honey,
  with the reach set at about five tiles. A flower pot also counts.
- **A machine sits where the player puts it,** on the farm, as with any placed
  object. A cask later goes in the cellar (see "Left for later"). A machine can
  be picked up at any time, working or not: a working batch is cancelled and
  the input comes back (SC-50, owner 2026-11-07, built in parity pass 521). A
  bee house loses its batch.
- **Selling.** Machine goods sell through the shipping bin and the shop at the
  same price (`28_shipping_bin.md`). The Artisan profession adds its 40 percent
  when the good is made, so the price is fixed then.

### Placeholder prices

Our own rule of thumb, tuned in playtests:

- Jam and pickles sell for about twice the raw item plus a flat sum.
- Wine sells for about three times the fruit. It is the best fruit use.
- Cheese and mayonnaise sell for about two to three times the raw egg or milk.
- Truffle oil sells for far more than a truffle, to make the pig worth its
  price. Oil from corn or sunflower is cheap and mostly an ingredient.
- Honey sells by flower type, with rare flowers worth the most.

## The kitchen

- The first farmhouse upgrade adds a kitchen with a stove and a fridge. The
  stove is the cooking screen. The fridge has 36 slots and counts as part of
  the inventory for any recipe.
- The cookout kit at foraging level 3 lets the player cook in the field, using
  only the pack.
- The player starts with one recipe, a simple fried egg.
- All other recipes must be learned before they can be cooked. A locked recipe
  shows as a silhouette.
- Later upgrades (Stardew: 65,000g and 100 hardwood for the children's rooms,
  then 100,000g for the cellar) are not designed here. See
  `25_stardew_system_review.md`, "Farmhouse and upgrades". The cellar upgrade is
  where the cask arrives.

## Buffs and eating

Decided with the owner and built 2026-12-30. Numbers: `07_tuning_numbers.md`, "Cooking". Code:
`src/core/meals.ts`, effects in `src/content/meal-effects.json`, each dish's effect in
`src/content/dishes.json`.

- One food effect is active at a time. A new food with an effect replaces it. A food with no effect
  leaves the active one in place.
- A drink effect is a separate slot and stacks with the food effect. The drinks are herb tea,
  honeyed milk and tower tonic.
- Each effect lasts 6 game hours, and ends with the day at the latest.
- The item tip and the cooking screen say the effect in plain words. The HUD shows the dish's
  picture and the time left above the energy and health bars.
- A player who is full may still eat or drink for the effect.
- Effects are per player and are saved. An older save has none. A guest's food is eaten on the host.
- Dishes restore energy, and health at half that value.
- A cooking-quality item (the equivalent of Qi Seasoning) is not planned.

| Effect | Dishes and villager suppers |
| --- | --- |
| Tools use 25% less energy | Hearty omelette, Inn custard, Farmhouse stew, Dilly's Pot, Hattie's Supper, Rufus's Pie, Tilda's Bowl |
| You walk 15% faster | Market pie, Runner's porridge, Fitch's Hash, Linnet's Bowl, Pim's Plate, Toby's Pie |
| 1 crop in 5 is a grade better | Mayonnaise slaw, Pumpkin soup, Alder's Plate, Hester's Plate, Walter's Hash |
| 1 forage in 5 gives a second one | Mushroom stew, Camp scramble, Podge's Pot, Greencoat's Hash, Wren's Supper |
| Fish are easier to land | Fisher's stew, Rushie's Supper, Thalwen's Plate |
| 1 ore rock in 5 gives one more ore | Harvest hotpot, Bramwell's Hash, Korvi's Pot, Marl's Hash |
| You hit 15% harder | Innkeeper's roast, Lane's Pot, Cuthbert's Plate |
| Defense +3 | Cheese melt, Maren's Pie |
| 30 more health | Healing broth |
| A bit more luck | Honey cake, Jam tart, Barnaby's Pie, Dorrie's Bowl, Remembrance stew |
| You walk 10% faster (drink) | Herb tea |
| Tools use 15% less energy (drink) | Honeyed milk |
| A bit more luck (drink) | Tower tonic |
| Energy only | Fried egg, Baked potato, Garden salad, Bread |

## Dishes

The owner wants the full Stardew count and a share for every ring, so the
total target is **81 recipes**, the number the saved Cooking page lists. Our
own names, flavour and ingredients apply to every one.

| Ring | Share (placeholder) | Source of ingredients | How they are learned |
| --- | --- | --- | --- |
| 1, the home valley | about 40 | Farm crops, forage, fish, animals, machines | Friendship mail, inn kitchen, skill levels, cookbooks |
| 2, the regions | about 25 | Regional ingredients, new crops and fish | Regional friendship, a regional cookbook per region |
| 3, the dark edge | about 16 | Rare late ingredients | A few cookbooks and late rewards |

- **The 81 includes more than ring 1 can supply.** Some Stardew recipes come
  from a TV chef show or from Ginger Island, and we have neither. Those slots
  go to ring 2 and ring 3 as dishes of our own, not to copies. Counted from the
  saved Cooking page (SC-21): 32 of the 81 are taught by the TV chef show, 3 are
  bought or traded on Ginger Island, and 2 more come from the island villager's
  friendship mail. That is about 37 slots to fill with our own dishes, if we
  copy none of them.
- **Ring 2 and ring 3 recipes wait for those rings.** Their regions are not
  designed yet. This note reserves the count, and each region note lists its
  dishes. The first build and M3 need ring 1 only.
- **Recipe sources.** The Stardew set is a mix, and ours follows it:
  - Friendship mail from the cast at 3 and 7 hearts (our 5 and 10 steps are
    tuned in the cast notes).
  - A skill level reward, one dish at certain levels of each skill.
  - The inn kitchen, which sells a few dishes and cheap starter recipes
    (`20_ring1_cast.md`, the inn keeper's family).
  - A cookbook, bought or found. No TV show.
  - A bundle reward (bundles 17 and 22 already give dishes).
- **Bundle dishes stay satisfiable in ring 1.** Bundles 22, 24 and 27 ask for
  dishes. Each must be cookable from ring 1 ingredients, or the hall chain
  would be gated on ring 2.
- **A dish list is data,** in a new file under `src/content/`, one record per
  dish: id, ingredients, energy, buff and duration, source, sell price. The
  design lists them in a note once the first 40 are drafted, not in this one.

### Achievement tie

The completion tracker (#196) has three cooking goals in Stardew: cook 10,
cook 25 and cook all. The same three fit our tracker, scaled to the list.

## Why this shape

Machines turn farm output into a second loop of waiting and collecting, which
is gentle on a tablet because there is no queue and no fail state. Cooking turns
the same goods into a buff with a reason to plan the day. Tying the kitchen to
the house upgrade gives the upgrade a payoff, and tying recipes to friendship,
skills and rings gives each of them a second use.

## The cask and the dye vat, built (2026-11-09, #602)

Settled where the notes left gaps. All numbers are placeholders (note 07).

- **The cask ages goods only in the cellar** (placing superseded, see "As built" below). It is a backpack item
  (`cask`, crafted from 40 wood, wood standing in for Stardew's hardwood as in
  the house upgrade). The recipe is known once the cellar stairs are built
  (tier 3). A held cask is stood on a clear floor tile of the cellar, with no
  count cap, only floor space (Stardew, SC-144: its cellar comes with 33 but takes 125
  with paths). The farm refuses it. Casks are not in the machine
  save list: the save holds `casks` (tile, and the good with its starting
  quality and the day it went in). An older save has none.
- **Aging.** One good per cask, no queue. It takes wine, mead and cheese
  (goat cheese too). The good keeps its starting quality as a floor and gains
  silver and gold by days in the cask: wine 14 and 28 days, mead 7 and 14,
  cheese 3 and 7 (Stardew's figures, checked on the saved Cask page, SC-82). A further step to Hearthsilver follows gold after the same number of days again as silver to gold (wine 42 in all, mead 21, cheese 11; placeholder, note 07).
  Taking it out early is allowed and gives the grade reached. Time is counted
  in whole game days, so a cask works while the player is away.
- **Use.** Hold a good and face the cask to load it. Action reads the cask
  and takes a Hearthsilver good out (the top grade). The axe or pickaxe takes the good out at any time,
  or an empty cask up, so a stray press never resets the ageing. A Hearthsilver good
  shows the ready mark. Beer and pale ale are built (keg in `processing.ts`,
  cask days in `cask.ts`). Not built: cask count upgrades, a cask in the farm cave.
- **As built (2026-11-25): casks can be placed anywhere a machine can, but take goods only in the cellar** (owner ruling, matching the saved Cask page: placed anywhere, ageing only in the cellar). A cask stands on the cellar floor or on clear farm ground (the same rule as other machines, `places` in `placeables.json`: farm and cellar; (since extended to house and shed floors, see the next entry)). Off the cellar, a held good is refused with "Casks only age goods in the cellar." and nothing is taken; an empty farm cask lifts with the hand, axe or pickaxe. Each `PlacedCask` now records its `map`; saves without it load as cellar casks.
- **As built (2026-11-25): machines and casks on house and shed floors** (owner ruling, Stardew; the saved Cask page says casks "can be placed anywhere"). Every processing machine can stand on a house floor (the farmhouse or any cabin) or a shed floor, working as on the farm (inputs, timers, outputs, any player collects). The exception is the bee house, which needs the flowers outside and stays on the farm; sprinklers, lightning rods, heaters, scarecrows and tappers are not machines and stay outdoors. A cask indoors still takes goods only in the cellar. Indoor machines live in `g.indoorMachines` (each records its `map`; saved as `indoorMachines`, absent in older saves, so farm machines load unchanged), block walking and the furniture tile rule, lift with the hand, axe or pickaxe, and guests place and lift them (and casks) through `home-place` and `home-pickup` (`src/core/homeplace.ts`). No shed map is built yet: the ids `shed`, `shed-...` and `shed@...` are reserved so a shed floor takes machines the day one exists.
- **The dye vat** is the Dyer's bundle (23) reward, a machine on the farm like
  the keg, and its recipe comes with the bundle only (40 wood, 10 stone, 10
  fiber). One flower, berry or crop in, one dye out after 1 day:
  daffodil to yellow, sweet pea to pink, red cabbage to purple, cranberry to
  red, bramble berry to indigo, crocus to violet. Each dye sells for 120g. Dyes
  have no other use yet: tailoring (note 10) and bundle 29 will ask for them.
  The Dyer's bundle is built in the Guests' Board room (4 of 6, any quality; it stood in
  the Hearth until 2026-11-10, note 77 "Owner decisions 2026-11-10").
  **Changed 2026-11-08 (owner, Stardew dyes many items):** the vat takes any plant
  or flower, each with a colour. The six goods above are only the first rows.
  The full list of inputs and colours, and what the Dyer's bundle asks for, are
  open design items, waiting on the saved Dye Pot page (Stardew takes certain flowers, forage and gems, one colour each; unchecked, owner 2026-11-08 round two).
  **Decided 2026-11-08 (owner, after the saved Dyeing page, SC-95): both
  follow Stardew.** The dye station is six pots (red, orange, yellow, green,
  blue, purple), one item in each, all six used up, then hue, saturation and
  value sliders pick any colour for the clothes being worn. Stardew's pots stand
  at the tailor's house beside the sewing machine, need the player to wear the
  piece, and ignore item quality. The accepted items are a broad list by pot
  colour: flowers, forage, gems, fish, dishes and tools, with jelly, juice,
  pickles, wine, dried goods, smoked fish and roe taking the colour of their
  ingredient (aged roe too, built 2026-11-12, note 93). This replaces the single-input vat and its fixed dyes. Open
  design first: the clothing and look system (note 10) it needs, whether the
  built vat and the Dyer's bundle (23) stay, and where our pots stand. #660
  waits on that design. Cask days follow Stardew's, to be checked (SC-82).
- **Dye vat, any plant (built 2026-11-10, #660).** The vat takes any plant,
  flower or berry in `src/content/dyes.json`, one colour each (31 rows over
  crops and forage; our own table, colours chosen by look, not copied from
  Stardew). Nine colours: red, orange, yellow, green, blue, indigo, violet,
  purple and pink, each a 120g dye. Quality is ignored. The six pot station and
  sliders above stay for the clothing and look design (note 10); this vat is the
  simple machine until then. Not in the table: fruit tree fruit, shells, nuts,
  mushrooms. **The Dyer's bundle (23) is unchanged:** 4 of the six raw colour
  goods, because its reward is the vat itself, so the ask cannot be dyes.
- **The greenhouse is built** (`31_farm_growth.md`, "Built (#602)").

## Left for later

- **Ale and pale ale** for the cask: built (beer from wheat, pale ale from hops, `processing.ts` and `cask.ts`).
- **A dehydrator** is built (placeable and recipe, farm cave).
- **Recycling and a worm bin:** the recycler and worm bin are built placeables. Recycling for trash is in `21_fishing.md`.
- **Artisan goods from trees and tapping** (maple syrup and similar). They need
  trees and the Tapper profession (`26_seasons.md` and the foraging
  professions).

## Open

- **Crystalarium (owner answers 2026-11-12, #870).** It copies gems and minerals only.
  The copy time follows Stardew's table by value (saved Crystalarium page: quartz 7
  hours, topaz 18 h 40 min, amethyst 22 h 40 min, emerald and ruby 2 days 2 h, jade
  1 day 16 h, diamond 5 days, minerals 3 days 11 hours), about 100 to 150g a day a
  machine, rescaled to our day length when built. Bundle 27 gives the first machine
  and its recipe, and more can be crafted: 99 stone, 5 gold bars, 2 Hearthsilver bars
  (in place of Stardew's iridium) and 1 battery pack (the lightning rod makes them).
  Costs are placeholders for note 07. Pulling the machine with a tool returns the
  gem inside (Stardew). The rest of the reward pass is in `16_bundles.md`.
  **Built (2026-11-12):** `crystalarium` machine (`processing.ts`, `copyMinutes` by gem, rescaled from
  Stardew's 1,440-minute day to our 1,600), farm placeable, Harvest Feast recipe, art, tests. It
  restarts the same copy each time it is emptied; the gem stays inside until the machine is pulled.
  Placeholders: our six gems are matched to Stardew's tiers by price (400g ruby time, Glimmerstone
  as diamond), quartz is included, sell price 500g.
- Our own items to stand in for Stardew's special craft ingredients.
- Machine times and sell prices are set for the jar, keg and bee house in
  `07_tuning_numbers.md` (2026-10-31, Stardew's). The charcoal kiln (30 min) and
  seed maker (20 min) are set too.
- The inn kitchen's exact stock and prices.
- The split of the 81 recipes between rings once the regions are designed.
- The house upgrade price is Stardew's and may need tuning, since our economy
  is untested at that scale.

Since note 146 (G4) the stove shows the dishes as a grid of icons with a detail panel, like crafting; a dish with no icon shows its name in the cell.

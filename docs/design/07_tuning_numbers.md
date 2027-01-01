# 07 Tuning numbers (draft)

Renamed 2026-12-30 (note 155): slime proof ring is now Gloop guard ring, Sturdy band is
now Shake-off band, cherry bomb is now pop bomb, mega bomb is now big bomb, basic
retaining soil is now damp mulch, quality retaining soil is now rich damp mulch, Life
Elixir is now Healing flask, Miner's Treat is now Digger's toffee, Oil of Garlic is now
Garlic ward oil, Winter Night Market is now Winter Lantern Market, Coopmaster is now Hen
friend, Agriculturist is now Quick grower. Older entries below may use the old names.

Status: draft. Every number the first playable uses, in one place, so playtests
can say "too slow" and point at a number. Nothing here is balanced yet.

"From memory" means the value was recalled from Stardew Valley and not checked
against any source. Our own values are marked as such. Per ADR 0002 we copy no
content, so any value can change freely once playtests say so.

## Day and energy

Source: `src/core/clock.ts`, `src/core/energy.ts`, `src/core/day.ts`,
`src/scenes/FarmScene.ts`.

- The day runs from 6:00 am to 2:00 am (20 hours). From memory.
- One clock tick is 10 game minutes every 7 real seconds, so a full day is
  about 14 real minutes if the player only stands still. Ours, unchecked.
- Maximum energy is 270. From memory.
- Each tool use costs 2 energy and no game time. Ours: time per action is not
  modelled yet, so energy is the real limit and the clock is only pressure.
- Sleeping before the day is over restores all energy for free, up to 12:10 am;
  later bedtimes lose some (see "Energy rules, built 2026-11-23" below).
- Passing out costs 10 percent of money, capped at 1000, only outside the
  farmhouse. The next morning has 50 percent energy after exhaustion or a
  pass-out at 2 am. Checked against the wiki 2026-10-31.

## Money and shop

Source: `src/core/save.ts`, `src/core/toolbar.ts`, `src/content/crops.json`.

- A new game starts with 500g and 15 parsnip seeds. Money from memory, seeds
  ours.
- Seeds cost the listed seed price and goods sell for the listed sell price.
  Seeds can be sold back for half the price they cost (rounded down). Ours.

Crops (season, days to grow, seed price, sell price):

- Parsnip: spring, 4 days, 20g, 35g. From memory.
- Potato: spring, 6 days, 50g, 80g. From memory.
- Cauliflower: spring, 12 days, 80g, 175g. From memory.
- Melon: summer, 12 days, 80g, 250g. From memory.
- Tomato: summer, 11 days then regrows every 4, 50g, 60g. From memory.
- Radish: summer, 6 days, 40g, 90g. From memory.
- Green bean: spring, 10 days then regrows every 3, 60g, 40g. From memory.
- Kale: spring, 6 days, 70g, 110g. From memory.
- Garlic: spring, 4 days, 40g, 60g. From memory.
- Hot pepper: summer, 5 days then regrows every 3, 40g, 40g. From memory.
- Corn: summer, 14 days then regrows every 4, 150g, 50g. From memory.
- Red cabbage: summer, 9 days, 100g, 260g. Checked against the saved Crops page (2026-11-06). Stardew sells its seed from year two only. We do not.
- Wheat: summer and fall, 4 days, seeds 10g, sells 25g, inedible, grain for the Fodder bundle (`63_bundle_pools_part_two.md`). Checked against the saved Crops page (2026-11-06). Built: in `crops.json`, and the keg makes beer from it (`processing.ts`).

Fall crops (decided 2026-10-31, `35_bundle_pools.md`). The owner chose to match
the saved Stardew Fall Crops page for our equivalents, as spring and summer do.
Our names and items. Unchecked in play:

- Pumpkin: fall, 13 days, 100g, 320g. Not food.
- Eggplant: fall, 5 days then regrows every 5, 20g, 60g.
- Sweet potato: fall, 10 days, 60g, 160g.
- Beet: fall, 6 days, 20g, 100g.
- Cranberry: fall, 7 days then regrows every 5, 240g, 75g. Gives 2 berries a
  harvest, so crops need a yield field in `crops.json`.
- Artichoke: fall, 8 days, 30g, 160g. Stardew holds it back to year 2. Ours is
  open in year one, which makes it the best value fall crop. Check in play, and
  hold it back if it does too much.
- Corn already grows in summer and fall (14 days then every 4, 150g, 50g). Its
  season list in `crops.json` adds fall.
- Crops that are alive when fall ends die, as spring and summer crops do. There
  are no winter crops outdoors, and the greenhouse is built (`greenhouse.ts`).

A crop grows one day for each day it was watered, and withers when its season
ends. Only crops with `regrowDays` in `crops.json` regrow after harvest. Rain waters every plot overnight.

## Seasons and weather

Source: `src/core/calendar.ts`, `src/core/weather.ts`.

- A season is 28 days and there are four (spring, summer, fall, winter, see
  `26_seasons.md`; the first playable has two). From memory for the length.
- Chance of rain per day is 20 percent in spring and 15 percent in summer. The
  first day of a season is always sunny. Ours.
- Tomorrow's weather is rolled a day ahead and shown when the player uses the
  bed, like Stardew's TV forecast.

Fall, winter and storms (decided 2026-10-31, from the saved Stardew Weather and
Lightning Rod pages where marked, otherwise ours and unchecked):

- Rain chance per day: fall 20 percent (ours, matching spring). Winter has no
  rain and no storms, as in Stardew. Winter snow replaces it: 30 percent of
  days (ours, the saved pages give no chance). Snow is only a look and a
  forecast, since no crop grows outdoors.
- Windy days (note 166, ours): 12.5 percent of days in spring and 20 percent in fall (`WINDY_CHANCE`), none in summer
  or winter, never day 1 or a festival day. Gusts have 2.5 to 7.5 s of calm between them (`WIND.windyCalmMs`), a tree
  sways about every 5 s (`CROWN.windy`, as in a storm). Petals and leaves (`DRIFT`): 3.4 per 100 by 100 px, at most 240,
  42 to 70 px a second downwind, 2.6 to 4.6 s a flight, 30 percent land and lie 1.4 s, a gust pushes up to 14 px. The
  wind sound is at 2 (storm 2.8, winter and the mountain 1), times the loop's gain of 0.5. Footsteps are levelled at
  -30 dB in their recipes (sand -31), manifest gains 0.22 to 0.49 (`107_audio.md`).
- Storms: a rain day in spring, summer or fall is a thunderstorm 25 percent of
  the time (ours). A storm waters the plots like rain and the forecast names
  it. Storms never happen in winter, and a festival day is always sunny, so a
  festival beats a storm.
- Fixed storms (Stardew): summer day 13 and day 26 are always storms, every
  year, on top of the random ones. The first day of a season stays sunny.
- Strikes (Stardew's model, with our numbers): on a storm day, every 10 game
  minutes while the farmer is awake there is a 3 percent chance of a strike
  (ours). About 2 to 3 strikes if the farmer is up from 6 am to 8 pm, and more
  the longer they stay up, as the saved page says.
- A strike lands on a lightning rod with chance `1 - (charged rods / all rods)²`
  (Stardew's formula). With no rod, or when it misses, it does nothing: our
  storms never harm the farm (`34_crafting.md`). A rod that is hit makes one
  battery pack the next morning and ignores more strikes that day. A rod can be
  anywhere on the farm map, and the player need not be on the farm when the
  strike lands (both Stardew).
- Expected packs: a single rod always catches the first strike, and a storm
  day has at least one strike about 9 times in 10 (3 percent over 84 ten
  minute ticks), so one rod makes about 0.9 packs a storm. A second rod only
  pays if a second strike falls. At 20, 15 and 20 percent rain with a quarter
  of rain days stormy there are about 1.4, 1 and 1.4 random storms a season,
  plus the 2 fixed ones in summer, so roughly 6 storms in the three seasons.
  Packs are only wanted from slice 3, when the rod arrives (bat wing, decided
  2026-10-31), so storms are weather only in slice 1. Six storms may be too few
  if lamp-posts, the crystalarium and more are each wanted.
  Raise the storm share or the strike chance if play finds packs scarce.

  Built (#522, weather only): `stormy` is a weather, 25 percent of rain days outside
  winter (`STORM_SHARE`), summer days 13 and 26 always (`FIXED_STORM_DAYS`),
  festival days and day 1 still sunny. It waters like rain, the bed forecast and
  morning report name it. Strikes, rods and packs were built in placement step 3 (note 89).

Footprints on snow (note 159, `src/core/footprints.ts`; placeholders): full for 5 s, fading evenly and
gone at 15 s; a pool of 720 prints, the oldest first; a print every 11 px for people, 14 for the horse, 9 for farm
animals and 7 for the pet and coop animals; 2 px (people) or 1 px to the side of the line; a move of over 16 px
in one frame is a jump and starts a new trail.

## Foraging

Source: `src/core/forage.ts`, `src/content/forage.json`.

- Up to a quarter of the farm's forage spots hold a good each morning, and the
  count is random from none to that cap. Ours.
- Spring goods: daffodil 30g, wild leek 60g, dandelion 40g, wild horseradish
  50g. Summer goods: wild grape 80g, spice berry 80g, sweet pea 50g. Later additions: spring onion 8g, salmonberry 5g (spring) and
  fiddlehead fern 90g (summer). The prices
  are ours and unchecked.
- Berry bushes (note 152, `src/content/berry-bushes.json`): salmonberries hang on bushes only, spring 15 to 18, and
  bramble berries on bushes fall 8 to 11 besides the ground (Stardew days). An empty bush fills on a 20 percent chance a
  morning, one berry a shake and one more per 4 foraging levels, 1 foraging XP a berry. The chance and the berry steps
  are placeholders.
- Fall goods (decided 2026-10-31, from the saved Stardew Fall page where our
  good has an equivalent, otherwise ours): bramble berry 20g (energy 25),
  hazelnut 90g (30), wild plum 80g (25), field mushroom 40g (38), crab apple
  30g (20), rose hip 45g (15), chestnut 50g (30), wild garlic 35g (15).
  Bramble berry, crab apple, rose hip, chestnut and wild garlic are ours. The
  bramble berry price is from memory.
- Winter goods (from the saved Stardew Winter page where matched): crocus 60g
  (not food), snowdrop 80g (not food), winter cress 40g (20), pine nut 70g (25),
  holly sprig 80g (not food), frost root 70g (10) and snow tuber 100g (30). The
  last two come from the soil, not forage spots (below). Snowdrop, winter
  cress and pine nut are ours.
- Winter soil digging (decided 2026-10-31, as in Stardew's Winter page):
  tilling farm soil in winter has a small chance to turn up a frost root or a
  snow tuber. Placeholder: 3 percent a tile, two thirds frost root. Stardew's
  chance is not in the saved page. Tilling any soil has a 3 percent chance of clay (placeholder, decided 2026-11-08, Stardew's Hoe page says tilling may yield clay but gives no chance). The hoe gives no ore on the farm.
- Rare finds (bundle 6): morel 150g (spring), chanterelle 160g (fall, energy
  75), snowcap mushroom 140g (winter), wild ginger 120g (any season, energy 20)
  and cave mushroom 200g (mine floors 1 to 10). Ours, with morel and chanterelle
  near Stardew's. A rare spawn is 5 percent of forage spawns in the season, and
  3 percent of the mine floor's forage spots. Placeholders.
- Forage spawn cap is unchanged in fall and winter (a quarter of spots).

## Skills

Source: `src/core/skills.ts`.

- Ten levels. Total XP needed: 100, 380, 770, 1300, 2150, 3300, 4800, 6900,
  10000, 15000. From memory.
- A forage pickup gives 7 XP. A harvest gives `floor(16 * ln(0.018 * price + 1))`.
  From memory.
- Levels raise the chance of better quality goods, and farming levels trim
  swing energy (see below). At level 5 each skill asks for a profession (see
  Professions). Every skill's level 10 choices are built.

## Professions

Source: `src/core/professions.ts`. One choice per skill at level 5, permanent.
After Stardew's level 5 choices, but with the animal and wood options replaced
by ones that fit our game. Ours, unchecked. Mining and combat have no level 10
tier yet.

- Farming: Tiller (crops sell for 10 percent more) or Quick grower (crops grow
  20 percent faster since 2026-12-30, which saves two days on a 12 day crop and
  nothing on a 4 day one).
- Foraging: see the foraging tree below (Botanist moved to level 10).

Built 2026-11-11 (`23_animals.md`, decided 2026-10-30): Stardew's tree for
farming. Level 5 is Rancher (animal goods sell for 20 percent more) or Tiller.
Level 10 is Hen friend or Shepherd under Rancher, Artisan (artisan goods 40
percent more) or Quick grower under Tiller. Quick grower moves to level 10.

Foraging professions, decided 2026-10-31, built 2026-11-23
(`src/core/professions.ts`, `src/core/tracker.ts`, `src/scenes/farm-tracker.ts`).
After Stardew's foraging tree, with our names. Level 5 is Forester or Gatherer.
Level 10 is Lumberjack or Tapper under Forester, Botanist or Tracker under
Gatherer. Gatherer stays as built (20 percent chance of a second good).
Botanist moved from level 5 to level 10, as Quick grower did: an old save with
a level 5 Botanist loads as Gatherer with Botanist as its level 10 pick
(`save.ts`, as for Quick grower). Botanist makes forage, and the bat cave
fruit, always the top grade (Hearthsilver, see Quality). Tracker draws small
arrows at the screen edge toward forage out of sight on the current map, up to
6, nearest first (`trackerArrows`), and since 2026-12-30 each wild area grows
one more forage a day (`TRACKER_EXTRA_FORAGE`, note 155). Placeholders, ours, none of them decided:

- Forester: trees, stumps and fruit trees give 25 percent more wood, rounded
  down (`FORESTER_WOOD`). Placeholder: nothing was decided for it.
- Lumberjack: a felled common tree has a 25 percent chance to hold 1 hardwood
  (`LUMBERJACK_HARDWOOD_CHANCE`). Placeholder.
- Tapper (profession id `tapmaster`, since `tapper` is the item): tapped goods
  (resin, syrup, tar) sell for 25 percent more (`TAPPER_BONUS`). Placeholder.
  Trees, wood and the tapper are built (notes 36, 43, 92), so these are real
  but unbalanced.

## Tool upgrades and energy

Source: `src/core/upgrades.ts`. Four tools (hoe, can, pickaxe, axe) have five tiers
(basic, copper, steel, gold, Hearthsilver). The smith takes 2000g, 5000g and
10000g for tiers 1 to 3 and nothing in gold for the Hearthsilver step, plus 5
bars of that grade (copper, iron, gold, Hearthsilver) each step, and keeps the
tool 2 days (`UPGRADE_COST`, `UPGRADE_BARS`, `UPGRADE_DAYS`; `44_tool_upgrades.md`).
From memory for prices.

- A swing costs `2 - 0.25 * tier - 0.1 * farmingLevel`, never under 0.5. The
  level term is from memory, the tier term is ours. Energy can now be
  fractional and the HUD rounds up.
- With 500g to start, an upgrade is a mid game goal.
- Playtest check (expert run, no upgrades bought): 7322g in hand when the last
  bundle was handed in on day 41 and 8297g after the end screen. So the 2000g
  and 5000g tiers are reachable well inside two seasons. The 10000g tier
  is not reached by day 41 by an expert who also funds every bundle; it is a
  late goal, which fits. A casual player will not reach it.

## Eating

Source: `src/core/actions.ts` (`eat`), `energy` fields in the content files.

- The player eats the held item with F or the Eat button. It takes no game time
  and is refused at full energy, so food is not wasted.
- Crops and most forage restore energy, with values from memory of Stardew:
  parsnip 25, potato 25, cauliflower 75, melon 113, tomato 20, radish 45,
  green bean 25, kale 50, garlic 20, hot pepper 13, corn 25, red cabbage 75,
  leek 40, dandelion 25, horseradish 13, wild grape 38, spice berry 25,
  salmonberry 25, fiddlehead fern 25, spring onion 5. Daffodil and sweet pea are
  not food. Fall crops: eggplant 20, sweet potato 45, beet 30, cranberry 38,
  artichoke 30. Pumpkin is not food. The fall and winter forage values are
  with their prices above.
- Silver restores x1.4, gold x1.8.

Stable (decided 2026-11-06, `59_horse.md`): 10,000g, Hardwood 100, Iron Bar 5, two
days, from the saved Stable page. Against the expert run above (7,322g on day 41)
it is a late goal, like the 10,000g tool tier. Hardwood supply is the open part
(built 2026-11-07: 2 per large stump, note 43; the Woodland farm has 6 that regrow
every 4 days, the Standard farm 3 that do not, so 100 is out of reach on Standard
until the Secret Woods exists).
The carpenter's temporary Hardwood sale (200g, owner 2026-11-08) is gone: the
Secret Woods supply replaced it (#639) and no shop code sells Hardwood now.

## Backpack

Source: `src/core/inventory.ts`, `src/core/upgrades.ts`. The backpack starts at
12 slots and can grow to 24 (2000g) and then 36 (10000g), bought in the shop.
Sizes and prices from memory. The toolbar shows 12 slots at a time; Tab or the
Row button moves to the next row, as in Stardew.

## Quality

Source: `src/core/quality.ts`. Quality is part of the item id (`parsnip@gold`),
so each tier stacks and sells separately. Bundles take any tier.

- Tiers: normal, silver (x1.25 price), gold (x1.5 price), Hearthsilver (x2
  price, see below). From memory.
- Crops: gold chance is `0.2 * farmingLevel / 10 + 0.01`; silver chance is twice
  that, so a level 10 farmer gets about 21 percent gold and 21 percent silver.
  The soil term is in: `0.2 * soil * (level + 2) / 12` is added to the gold chance (`src/core/quality.ts`). From memory.
- Forage: gold chance is `foragingLevel / 30`, silver up to `foragingLevel / 15`.
  From memory.
  Checked against the wiki on 2026-10-31: both formulas match.
- Top grade, Hearthsilver (decided 2026-10-31, name confirmed by the owner
  2026-11-23, built 2026-11-23): a fourth tier above gold, named after the rare
  metal (`22_mines.md`). Its id suffix is `@hearthsilver`, so it stacks and
  sells apart. Placeholders, ours: price x2 (Stardew's top grade from memory,
  unchecked, SC-215), energy when eaten x2.2 (gold is x1.8), friendship gift
  bonus x1.4 on love and like (gold x1.25), cake points 150, Grange value points
  one higher than gold up to the item cap of 6, cloth doubling 75 percent, icon
  tint rose (`0xf09ab8`, silver is blue and gold yellow). Crops roll it only
  with farming level 8 and fertilised soil: the first 3 percent of the roll
  (`HEARTHSILVER_CROP_LEVEL`, `HEARTHSILVER_CHANCE`). Forage rolls it from
  foraging level 10 on the first 3 percent (`HEARTHSILVER_FORAGE_LEVEL`).
  Botanist forage is always Hearthsilver. Fruit tree fruit stays at gold.
  **Decided 2026-11-23 (owner, Stardew, checked on the saved Fishing, Animals and Cask
  pages), built 2026-11-23:** a perfect catch lifts a fish one grade (normal to silver,
  silver to gold, gold to Hearthsilver; `catchQuality`, `fishing.ts`). Animal goods reach
  Hearthsilver at an animal score over 0.95 (friendship / 1000 minus (1 - mood / 225), so
  near full friendship and full mood; `HEARTHSILVER_ANIMAL_SCORE`, placeholder). Casks
  age a good from gold to Hearthsilver after a further time equal to the silver to gold
  step (`cask.ts`, placeholder): wine 14 more days (42 in all), mead 7 (21), cheese 4
  (11), beer 7 (21), pale ale 8 (25). Bundles and orders treat it as above gold. Old
  saves load: an unknown quality suffix was always normal, and none of the
  saved numbers change.
- Wild seeds (decided 2026-10-31): forage is crafted into seasonal seeds that
  grow into forage goods and give foraging XP. Built in M3 with crafting.

## Fishing (slices 1 and 2 and the bait and lures of slice 3 built, the rest not)

Source: `21_fishing.md`. All of these are ours and are placeholders.

Built numbers (`src/core/fishing.ts`, `src/content/fish.json`, `rods.json`):

- Cast: 1.2 s to full charge, 20 game minutes per cast, 8 energy at level 0 and 0.1 less per fishing level (`CAST_ENERGY`, `CAST_ENERGY_PER_LEVEL`). Bite wait 1.5
  to 4.5 s, hook window 1.4 s (3 s with assist).
- Odds weights by rarity: common 6, uncommon 3, rare 1. Dawn ends at 8 am, dusk
  is the 2 hours before nightfall.
- Bar: lift 3.2 and gravity 2.2 (track per second squared), meter starts 0.3,
  gain 0.22 a second, loss 0.1 a second, fish pace `0.15 + 0.55 * difficulty / 100`
  (smooth x0.7, dart x1.8, the sinker down and floater up x1.3). Assist: bar x1.3,
  pace x0.6, loss x0.5.
- River fish prices: Reedling 40, Brookslip 45, Millrun 55, Ferrywhisker 120,
  Salmon 150, Hearthside Dace 110, Tallow Eel 170, Silverthread 320, Old Mossback
  280.

- Rods: Reed Pole 50g, Hazel Rod 400g, Heron Rod 1500g, Hearthwell Rod 4000g.
  Every rod can hook any fish the season, time and weather allow, and no level
  gates rare fish (`bite` in `fishing.ts`, note 21). Rods differ in bar width
  and cast range.
- Bar width as a share of the track: 0.30, 0.36, 0.42, 0.50 by rod. Assist adds
  30 percent. Cast range in tiles: 4, 6, 8, 10.
- Bait: Plain 3g (wait x0.7), Fine 12g (x0.5), Salted 8g (sea only, x0.5).
  Lures last 20 casts: Glint 250g, Moth 150g, Storm 150g, Whirligig 200g (wait
  x0.7), Wide Float 200g (bar +15 percent), Sounding Float 200g (shows the hooked fish), Magpie Hook 300g (1 cast in 5 gives
  a small treasure: a coin purse of `40 + 15 * level` gold 6 times in 10, else a
  trinket worth 30 to 120g). The Heron Rod has one lure slot, the Hearthwell Rod two.
- Built with bait and lures: a bite wait of 1.5 to 4.5 s is multiplied by bait and
  the Whirligig, rare, night and rain weights multiply the draw, a Magpie Hook
  chest appears in the bar 1 in 5 fights, 1 to 3 s in, height 0.1 of the track, fetch
  fill 0.7 per s and drain 0.2 per s (purse share 0.6), trinkets Tin Spoon 30g,
  Glass Bead 45g, Brass Button 60g, Cracked Locket 90g, Ring Box 120g. Plain Bait,
  Fine Bait, Salted Bait and the seven lures are sold at the fisher's counter on the delta (2026-11-09, #640).
- Delta fish prices (2026-11-09): marsh lake Marshlight 45, Bogwhisker 50, Sunk Boot
  Loach 40, Reed Cat 150, Catfish 130, Bullhead 120, Glassy Elver 300. Sea: Sardine 40,
  Skiff Sprat 40, Mackerel 60, Mullet 55, Cod 70, Kelp Ribbon 110, Harbour Ray 160,
  Herring 100, Lantern Squid 170, Crowned Tunny 350. Shore goods: Periwinkle 20, Razor
  clam 40, Whelk 55, Cockleshell 60, Pearly shell 180, Spiral shell 200, Sea fan 90,
  Pin urchin 160, Seaweed 20. Tide pool footbridge: 300 wood. Forage caps: marsh 3,
  Beach 5, tide pools 1.2 a night.
- Fish sell prices by rarity: common 40 to 90g, uncommon 100 to 200g, rare 250
  to 500g, cove fish 400 to 700g. Legends (built, `fish.json`): Hearthwell Carp 4000g, Valley King
  3500g, Moonlit Mother 3500g, Grandmother Hush 3000g, Great Hearthfin 3000g.
  Pearl Lobster 800g.
- Pots: 150g in the shop, one bait a day (any bait), junk 38 in 100 or 30 with
  Fine Bait, else one catch. The odds below are for a catch day. Fresh: Crayfish 35 in 100 (40g),
  River Mussel 35 (45g), Ladle Snail 20 (70g), Marsh Clam 10 (90g). Salt: Crab
  30 (60g), Periwinkle 30 (50g), Spiny Shrimp 20 (100g), Pearl Lobster 20
  (800g).
- Pearl Lobster odds: about 3 in 100 sea bites on a rod, about 1 in 5 a day in
  a salt water pot on a catch day, so about 12 in 100 a day after junk.
- XP: the harvest formula on the fish price, times 1.5 for a perfect catch. The
  level curve is the shared one in Skills.
- Quality: size roll `random(0,1) * (0.5 + 0.05 * level) + 0.1 * castDistance`.
  Silver at 0.33, gold at 0.67. A perfect catch lifts silver or gold one grade.
  A skipped fight (assist level two) gives no perfect lift.

## Village hall

Source: `src/content/bundles.json`.

- All 30 bundles are built in `bundles.json` (thirteen at first, then the Water room's six, then the rest; the Pantry was dropped 2026-10-31, see
  `16_bundles.md`): the ten below, plus Animal Goods and the Weaver's
  ("Animal-goods machines" section) and the Dyer's ("Cask and dye vat" section). First
  slice: Spring Foraging (any 4 of 6, 15 parsnip seeds), Summer Foraging (any 3
  of 4, 15 radish seeds), Spring Crops (4 of 6, 300g) and Summer Crops (4 of 6,
  400g). Added 2026-11-07 (`35_bundle_pools.md`): Winter Foraging (3 of 5,
  seed maker), Woodland (50 wood, 50 stone, 30 fiber, charcoal kiln), Autumn
  Crops (4 of 6, bee house), Quality Crops (3 of 4, 5 each silver or better,
  preserves jar), Artisan Goods (4 of 5, keg) and the Smith's (5 copper, 5 iron
  and 3 gold bars, 20 coal). Contents and rewards are ours.
- **Water room (2026-11-10).** Bundles 13 to 18 are built, nineteen in all (pools and rewards in note 21, "Built in slice 4, part two"). Placeholders: Fisher's stew (1 carp, 1 potato, 150 energy, 220g), the Beach charm (used since note 156) and the glow ring (worn since note 37).
- **Pools after build 4 (2026-11-07).** The stand-in pools are gone. Winter
  Foraging takes crocus, snowdrop, winter cress, pine nut and frost root; Autumn
  Crops the six fall crops; Quality Crops has pumpkin back; Artisan Goods takes
  apple in place of peach. Wine stays out of Artisan Goods (its reward is the
  keg), so it is 4 of 5 where note 35 has 4 of 6.
  The foraging bundles took the new goods; the first four crop and forage bundles are unchanged, as decided in
  `08_playtest_personas.md`.
- Headless sim (`npm run sim`): the bot plays every bundle but Winter
  Foraging, Autumn Crops, Quality Crops (it models two seasons), Woodland,
  Artisan Goods and the Smith's, which need bulk gathering, machines and
  mining. The expert finished those seven in a median of day 54 (44 of 50 runs
  by day 168, the rest wait on silver melons and corn). Quality Crops ends the
  run. "All played bundles" in its output is not the whole hall.
- Foraging bundles are easy (the simulation below ran before the extra goods
  made them easier). A simulation of a player who sweeps all 14 farm
  spots every morning finished Spring Foraging in a median of 5 days (90th
  percentile 9) and Summer Foraging in 3 (90th percentile 6), with no failures
  in 2000 runs. A real player walks and spends time, so expect longer.

## Full hall (proposed, 30 of 30 built)

Source: `16_bundles.md`. All placeholders, ours unless marked.

- 30 bundles in six rooms (6, 6, 6, 3, 5, 4). The counts follow Stardew.
  Built: all 30 bundles in `bundles.json` (6, 6, 6, 3, 5, 4 across Foragers'
  Shelf, Larder, Water room, Hearth, Guests' Board and The Last Seat), and all
  six rooms in `rooms.json` with the thresholds below.
- Rooms appear by bundles finished: Foragers' Shelf at the start, Larder and
  Water room after 1, Hearth after 2, Guests' Board after 3, The Last Seat after
  all of the other 26 (`opensAfter` "all" in `rooms.json`). Stardew's pattern comes from a forum reply and is
  unchecked.
- The Last Seat asks for 3 of each of four dishes, four gold fish, 10 bars, 5
  lamps, 5 bolts of cloth, 3 dyes, and for the last bundle 100 wood, 100
  stone, 20 bars, 10 bolts of cloth and 5,000g.
- The mines open on a fixed day announced by Old Greencoat. The day is not
  chosen.

## Mines and combat (floors and combat built in part, see `22_mines.md`)

Source: `22_mines.md`. All of these are ours and are placeholders. Stardew facts
are from memory and unchecked.

- 120 floors in three bands of 40 (copper, iron, gold). Iron nodes from floor 26 (owner, 2026-11-08): 6 percent of rocks on floors 26 to 40, 22 percent on 41 to 80, 6 percent from 81 (`mine-bands.json`, `fromFloor`). Hearthsilver on floors 100
  to 120. The lift stops at every floor once reached. A rest camp with a loot chest
  every 10 floors, no healing.
- Opening day: Spring day 5. Dry-streak ladder odds: 1 percent plus 0.5 percent per
  miss, capped at 25 percent. A killed creature rolls the same chance.
- Smelting: 5 ore and 1 coal a bar (2 coal for Hearthsilver), 30 minutes for copper, 2 hours for iron and about 5 hours for gold, as Stardew (decided 2026-11-03).
  The smith dwarf sells copper, iron and gold ore and coal, never bars. She gifts
  the furnace the morning after the first copper ore is handed over. Crafting it
  at mining level 4 makes more furnaces.
- Smith ore prices: copper ore 25g, iron ore 50g, gold ore 100g, coal 50g (about
  2.5 times the bar's sale value). Bars sell for about 60g, 120g and 250g, from
  memory.
- Charcoal kiln (Woodland bundle reward): 10 wood for 1 coal. Craft cost 2 copper
  bars and wood.
- Health 100, plus 5 per combat level. A touch costs 4 to 12. Grace after a hit is
  1.5 seconds (2.5 with the Nimble profession).
- Defeat: 10 percent of money lost, capped at 1000g (the pass-out rule), up to 3
  random stacks lost (1 in 3 each), one stack posted back. No loss of tools,
  weapons, seeds or bundle items. Assist mode loses no items.
- Professions at level 5: Prospector or Rockhound (mining), Steady or Nimble
  (combat). Mining level 10 (placeholders, note 22): Barwright (bars +50%) or
  Coalseeker (coal x2, furnace time x 1/2) under Prospector; Geode Hunter (geodes
  x2 again, cracked free) or
  Gemcutter (gems and minerals +30%) under Rockhound.
  Combat level 10: Bulwark (+25 health more) or Heavy Hand (+15% damage) under
  Steady; Quickstep (cooldown x 2/3) or Lucky Strike (25% of hits x2) under Nimble.
  Fishing (note 155): Trapper pots at half price and shellfish +25%; Treasure finder
  1 fight in 10 shows a chest with no Magpie Hook, 2 in 5 with it.
- Fifth tool tier: 5 Hearthsilver bars per tool, no gold. Any pickaxe digs it.
  Built 2026-11-08 with placeholders: smelt time 8 hours (480 minutes, unsettled in note 22), bar sells 1000g, top pickaxe swings 1 (stone to iron), 1 (gold), 2 (Hearthsilver rock), top axe 2 per tree and 1 per stump (note 44).
- Weapons: three families, four tiers each. The first build has the starter and
  copper tier of each.
- Weapon shop at the smith dwarf (#708, 2026-11-09, placeholders, no gate): the forged tiers
  are sold for coin, each priced as the old gold fee plus the bars at their sell value
  (copper 60, iron 120, gold 250, Hearthsilver 1,000). Copper tier 440g (was 4 bars and 200g),
  iron 880g (4 bars and 400g), gold 1,800g (4 bars and 800g), Hearthsilver 6,500g (5 bars and
  1,500g). All three families of a tier cost the same. Forging is off the screen, code kept.
- Built 2026-11-08 (part one of combat, note 22, all placeholders): food heals half
  its energy value. Pebbleback 3 health, touch 4, 24 px/s, sight 5 tiles, wind up
  0.6 s, pause 1 s; Dustmoth 2 health, touch 4, 20 px/s, sight 4, wind up 0.6 s,
  pause 1.2 s. A weapon hit dazes a creature 0.4 s. Assist: damage times 0.5 (up),
  wind up times 1.5. Weapons: Hazel Switch 2 damage, 0.35 s, 120 degrees; Rolling
  Pin 3, 0.8 s, 220 degrees, 4 targets; Pocket Sling 1, 0.7 s, 4.5 tiles; copper
  tier 3, 5 and 2 damage, forged for 4 copper bars and 200g. Creatures per floor
  2 to 5 (band 1). Drops: Pebbleback stone (always, 1 to 2) and copper ore (30
  percent); Dustmoth moth dust (60 percent, sells 30g) and fibre (50 percent).

- Built 2026-11-08 (part two of combat, note 22, all placeholders): creatures
  by band. Band 1: Rock Crab 6 health, touch 5, sight 2, armoured front; Mossbeetle
  5, touch 5, dash 120 px/s for 0.6 s; Gloop 3, touch 4, hops at 50 px/s, splits
  into a 1 health small one. Band 2: Frostnibbler 5, touch 6; Icicle Hopper 6,
  touch 7; Cave Bat 4, touch 8, dash 0.9 s; Nabbler 5, touch 6; Blue Gloop 5,
  touch 7. Band 3: Cinder Pup 8, touch 10; Lanternmoth 6, touch 9, pulse reach 3.5
  tiles; Old Digger 10, touch 12; Ember Gloop 8, touch 10. Wind ups 0.6 to 0.9 s.
  XP per kill 2 to 5, 8 to 10, 14 to 18 by band. Ring sources (note 94, placeholders): Defense ring +1 1000g after meeting the trainer, crabshell ring +5 (Rock Crab 60 reward, rebuy 5000g), slime proof ring rebuy 25000g, Sturdy band craft 2 copper bars, 25 moth dust, 25 gloop jelly at Combat 1. Slayer goals: Pebbleback 30,
  Dustmoth 250, Rock Crab 60, Mossbeetle 80, Gloop 500 (all colours), Frostnibbler
  100, Icicle Hopper 100, Cave Bat 100, Nabbler 60, Cinder Pup 75, Lanternmoth
  75, Old Digger 50. Steady +25 health, Nimble 2.5 s grace. Weapon damage by
  tier (starter, copper, iron, gold, Hearthsilver): blade 2, 3, 5, 7, 10; club 3,
  5, 8, 11, 15; sling 1, 2, 3, 5, 7. Forging: iron 4 bars and 400g, gold 4 bars
  and 800g, Hearthsilver 5 bars and 1500g. Drop sell prices 5 to 50g.

## Animals (draft; slice 1 built 2026-11-08)

Slice 1 built (`animals.ts`), all placeholders: base coop 4000g, 300 wood, 100
stone, 3 days, holds 4. Chicken 800g, grows in 4 fed days, one egg a night (50g,
energy 50, from memory). Silo 240 hay (100g, 100 stone, 10 clay, 5 copper bars, 2 days), hay 50g each at the carpenter, a cut weed
gives 2. Pet +15 friendship and +32 mood, grass +8 and 255 mood, unfed -20 and
-100, unpetted -10 and -30, slept outside halves mood. Start friendship 0, mood
128. Slice 2 (coop tiers) built, placeholders: big coop 10000g, 400 wood, 150 stone,
deluxe 20000g, 500 wood, 200 stone, 3 days each, holds 8 and 12. Duck 1200g,
egg (95g) every 2 fed nights, feather (250g) in place of the egg 25 percent of
the time at friendship 800 or more. Rabbit 8000g, wool (340g) every 4 fed
nights. Duck egg energy 75. Auto-feeder at the deluxe tier. Sell prices are
ours. Slice 3 (barn) built, placeholders: barn 4000g, 300 wood, 100 stone, big
10000g, 400 wood, 150 stone, deluxe 20000g, 500 wood, 200 stone, 3 days each,
holds 4, 8 and 12. Cow 1500g (base barn), milk 125g daily. Goat 4000g (big
barn), goat milk 225g every 2 fed nights. Sheep 8000g (deluxe barn), wool
(340g) every 3 fed nights, Moonwool 1200g with a 5 percent chance at friendship
800 or more, mood 70 or more. Pig 16000g (deluxe barn), truffle 625g on a fed
night it was let out. Incubator: big coop, one egg, hatches in 6 nights.
Auto-feeder at the deluxe barn. Sell prices are ours.

Source: `23_animals.md`. All of these are placeholders. Stardew facts were
checked against the Stardew Valley Wiki on 2026-10-30.

- Coop and barn, three tiers each, holding 4, 8 and 12. Building costs start near
  Stardew's: 4000g, 10000g and 20000g, plus wood and stone.
- Animals: chicken 800g, cow 1500g, duck 1200g, goat 4000g, rabbit and sheep
  8000g, pig 16000g. Each tier opens its species.
- Timers: chicken and cow daily, duck and goat every 2 days, sheep every 3 days,
  rabbit every 4 days, pig daily when let out (none in winter or rain).
- Friendship 0 to 1000 and mood 0 to 255, as in Stardew. Sleeping outside costs
  mood and that day's product, never friendship.
- A young animal grows up in about 4 to 5 days. The incubator hatches in about 6.

## Day, energy and season check against the wiki (2026-10-31)

Checked against the Stardew Valley Wiki pages Day Cycle, Energy, Spring, Summer,
Fall and Winter. Reference only, nothing copied (ADR 0002).

Confirmed, so "from memory" can become "checked": the 6 am to 2 am day, 14 real
minutes for a full day (10 game minutes per 7 seconds), 270 maximum energy, the
10 percent pass-out loss capped at 1000g, a 50 percent morning after exhaustion,
28 day seasons, spring crops dying on day 1 of summer, and the spring and
summer crop rows for parsnip, potato, cauliflower, garlic, kale, melon, radish
and red cabbage (days, seed price, sell price).

Energy rules, decided with the owner on 2026-10-31 and built 2026-11-23
(`src/core/energyrules.ts`, `energy.ts`, `day.ts`, `sleep.ts`, `roomworld.ts`):

- Late sleep gets a graded penalty. Placeholder steps (`LATE_SLEEP_LOSS`), in
  percent of maximum energy lost by bedtime, per 10 minutes after midnight:
  12:00 and 12:10 am 0, then 12:20 2, 12:30 4, 12:40 6, 12:50 8, 1:00 am 20
  (the bigger drop), 1:10 25, 1:20 30, 1:30 35, 1:40 40, 1:50 45, 2:00 am 50. A
  pass-out at 2 am is the half case (`HALF_MORNING`), so the flat 75 percent is
  gone.
- Exhaustion works like Stardew. Warnings as energy falls past 20 and 15 (a
  toast each), and "exhausted" at 0 (`tiredWarning`). At 0 or below the player
  is exhausted: walking speed is 0.6 times normal (`EXHAUSTED_SPEED`,
  placeholder), tools still work and drain energy below zero, and the day ends
  with a pass-out at -15 (`ENERGY_FLOOR`). The next morning has half energy,
  even if the player ate in between: `Energy.wasExhausted` stays set until
  the night, and is saved (optional field `exhausted`).
- Pass-out loses money only outside the farmhouse. `sleep()` takes a `safe`
  flag, which the scene sets for any house interior map (`isHouseMap`).
  Sleeping in bed was never a pass-out. Multiplayer: `RoomWorldOptions.inside`
  says who is in a home (the host session reads each player's reported map).
  Cabins have no interior map yet, so a guest passing out in the open still pays.
- The morning after a skill level gives full energy, whatever the night was.
  `Skills.levelledToday` is set by any level rise, cleared by the night, and saved
  (optional field `levelled`, per player too).
- A defeat in the mines runs the same code (energy to the floor, half morning,
  money lost since it is never at home) unless a level-up gave full energy.

- Nightfall moves by season, as in Stardew: 8 pm in spring and summer, 7 pm in
  fall, 6 pm in winter, with a gradual darkening outdoors. Built (`NIGHTFALL`
  and `darkness` in `clock.ts`): the light fades from an hour before nightfall
  over 90 minutes.
- The clock stops while any menu or dialog is open (shop, hall, inventory,
  prompts), so slow touch menus never cost game time. Built: a screen pauses the
  farm scene (`FarmScene.ts`).
- Seasons three and four have their own design note and are built.

Differences found (the four energy rows are built, see above):

- Late sleep, exhaustion, pass-out location and level-up morning: were
  differences, now built (2026-11-23), see the energy rules above.
- Nightfall: 8 pm in spring and summer, 7 pm in fall, 6 pm in winter, with a
  gradual darkening. Built since this was written (audit, 2026-11-10).
- Pauses: the clock stops in menus and dialogs there. Ours does too (built).
- Seasons: new forage, logs, rocks and grass appear on the farm at the start of
  each spring. Winter clears crops and weeds and stops outdoor growth. Fall and
  winter are built, see their notes.
- Not on these pages: the rain chance per season. Our 20 and 15 percent stay
  ours, and fall and snow chances are ours too (above).

## Weeds, fiber, sap and common trees (2026-10-31)

Full rules in `36_gathering_trees_sap_fiber.md`.

- Fiber: 50 percent from a cut weed. Grass gives hay only (as Stardew).
- Sap: 5 from chopping a mature tree, 1 from its stump (as Stardew).
- Tree chop: 12 to 16 wood, 0 to 2 seeds. Stump: 4 to 9 wood. Young tree: 4.
- Loose seed 5 percent a day, spread 15 percent a night within 3 tiles, off-farm
  regrowth 20 percent a night (all as Stardew).
- Ours, placeholder: 20 weeds on day 1 of spring, summer and fall, capped by
  free tillable tiles; weed spread 10 percent a night (rain 20, summer 15).
- Standard farm day 1 clutter (note 119, zoned 2026-12-01, ours, placeholders): 160
  grown trees (82 pine, 42 birch as `maple`, 36 oak), 70 young (stages 3 and 4), 60 large
  stumps, 350 rocks (most in the stone field), 300 weed and 450 twig markers: 1,390 of
  the 2,986 soil tiles the clutter may use (about 46 percent). The weed and twig markers
  are not yet seeded on a new farm (only area maps read them). Was 250 trees, 45 stumps,
  200 rocks, 150 weeds, 400 twigs.
- Standard farm pine stand (note 119 step 10.5, 2026-12-02, ours, placeholders): the
  stand thinned to 51 grown pines (trunks staggered, none within 2 tiles across in the
  same or next row, none within 1 across two rows away), 26 young pines, 14 large stumps
  and 6 massive logs, each 2 by 2 (a log is 4 `log` tiles with one flag, steel axe, 8
  Hardwood). The farm now has 141 grown trees (72 pine), 77 young, 42 large stumps and 6
  logs. Day 1 wood at foraging level 0: 2,793 (was 3,100), Hardwood 132 (was 120).
  Step 12.10 put 10 grown trees back on the farm edges (4 oak, 3 maple, 3 pine): 151 grown
  (75 pine), day 1 wood 2,978 (10 at 18.5 each; the owner's ruling guessed near 2,920,
  which is about 7 trees), Hardwood unchanged.
- Standard farm ground look (note 119 step 9, 2026-12-02, ours, placeholder): field earth
  on 885 of the 5,200 map tiles (17 percent, target 15 to 20), 779 of them on the 3,448
  tillable tiles; the other 2,669 tillable tiles draw as grass. Patches at least 8 tiles,
  every earth tile in a 2 by 2 block of earth. Was 3,448 earth (66 percent).
- Tree growth is Stardew's: 20 percent a night per stage, stage 4 twice as
  long, none in winter, fertilizer 5 days.
- Sell prices (2026-10-31, Stardew's, from the saved Foraging and Fiber pages):
  sap 2g, fiber 1g. Fiber is always normal quality. Sap cannot be eaten, which
  is ours: Stardew lets it be eaten for -5 energy.

## Start options (decided 2026-10-31, not built)

Audited 2026-11-10: no margin setting exists in `src/` (profit margin is not
built). Farm types are built (build 9, below).

- Profit margin: one setting for single player and multiplayer, chosen when
  starting a game. See "Profit margin" below. Bundle remix and a year-one
  guarantee are not offered for now.

## Profit margin (decided 2026-11-02, not built)

Checked against the saved Stardew Multiplayer page (Profit margins). Numbers
are ours where stated.

- **Steps:** 25, 50, 75 or 100 percent, default 100 (Stardew). The page warns
  that 25 makes early gold much harder to come by.
- **Where:** both modes, one setting at game creation. Stardew's page covers
  multiplayer only; single player is not checked. It is for balance against more
  players farming in multiplayer, and a difficulty dial for casual play in
  single player.
- **What scales (Stardew):** the sale price of goods, and the seed price at the
  shop. Seeds sold back still pay half the scaled price, rounded down (ours).
- **What does not scale (Stardew):** buildings and cabins, tool upgrades, other
  shop items, request rewards and village hall bundle items.
- **Rounding (ours):** price times margin, rounded down, never below 1g. The
  Stardew example is Wheat at 25 percent selling for 6g instead of 25g, which
  fits rounding down.
- **Fixed on purpose:** costs that do not scale make a low margin harder, which
  is the point. Playtest 25 before keeping it.
- **Fixed at creation (decided 2026-11-06, as Stardew).** This replaces the
  2026-11-03 decision that the host can change it later. The saved Multiplayer
  page says Stardew fixes the margin when the farm is made and only save editing
  changes it (SC-26). Ours is chosen at farm creation (25, 50, 75 or 100
  percent) and has no in-game setting, so there is no Options entry to design.
  In single player the player is the host and picks it at the same screen.

## Farm tools, trees and machines (2026-10-31)

Decided with the owner. Prices and formulas are Stardew's, from the saved
Sprinkler, Fertilizer, Fruit Trees, The Cave and Artisan Goods pages, unless
marked ours. Recipes are in `34_crafting.md`.

- Sprinkler sell prices (built 2026-11-07, as items): sprinkler 100g, quality sprinkler 450g (the
  iridium sprinkler, 1,000g, is not built: it needs iridium). Sprinklers are crafted and never sold in the shop.
- Fertilizer shop: basic fertilizer, basic retaining soil and speed-gro cost
  100g from Spring 15 of year 1. Quality fertilizer, quality retaining soil and
  deluxe speed-gro cost 150g from year 2. Sell prices: basic fertilizer 2g,
  quality fertilizer 10g, basic retaining soil 4g, quality retaining soil 5g,
  speed-gro 20g, deluxe speed-gro 40g.
- Fertilizer yield per craft: basic fertilizer 1, quality fertilizer 2, basic
  retaining soil 1, quality retaining soil 2, speed-gro 5, deluxe speed-gro 5.
  Our speed fertilizer takes the speed-gro slot (`34_crafting.md`). Built
  (`fertilizer.ts`, audit 2026-11-10): five items only, with one speed fertilizer
  (+10 percent growth, 20g sell, 100g buy) and no deluxe speed-gro. Shop prices
  are 100g and 150g from year 2 as above, and the sell prices match. Craft
  recipes exist for basic fertilizer and basic retaining soil only.
- Sprinkler add-ons are a Ring 2 item (owner, 2026-10-31), not in slice 1.
  Stardew sells 4 for 20 Qi Gems in the Walnut Room and rarely drops them from
  monsters in special quests (saved Pressure Nozzle and Enricher pages). Ours
  come from the warden head, our Qi-type figure (`09_story_and_lore.md`), in a
  Walnut Room-type offer. Her token, price and the rest of the offer are open
  until Ring 2 is designed. Their Stardew rules: both sell for 200g, a sprinkler takes one
  add-on, a nozzle widens reach to 3x3, 5x5 or 7x7 by tier, an enricher holds
  one fertilizer type, and a picked-up sprinkler gives its add-on back as an
  item.
- Fruit sapling prices, from Pierre's: apricot 2,000g, cherry 3,400g, peach
  6,000g, orange 4,000g, apple 4,000g, pomegranate 6,000g, 25,400g for all six.
  Banana and mango are Ginger Island trees and are left out.
- Fruit trees: 7 days a stage, 28 in all. Apricot and cherry bear in spring,
  peach and orange in summer, apple and pomegranate in fall.
- Fruit sell prices (normal quality, silver and gold use our x1.25 and x1.5):
  apricot 50g, cherry 80g, orange 100g, apple 100g, peach 140g, pomegranate
  140g. A tree's fruit gains one grade per year of age after maturity, to gold
  after two years. A third year waits for the top grade (see Quality).
- Fruit trees built 2026-11-07 (placeholders, ours unless the line above says
  otherwise): fruit eats for 38 energy at normal quality (Stardew's figure from
  memory, SC-52); a tree holds up to 3 fruit; a year for grading is the calendar
  year (`DAYS_PER_YEAR` is 112 now that there are four seasons, so one grade per 112
  days after maturity); a mature tree falls in as many axe swings as a common tree,
  gives 12 wood plus foraging level up to 4, 12 foraging experience, and its
  sapling back; a young tree falls in one swing for 4 wood; a sapling sells for
  half its price. What blocks a young tree's growth: a weed, rock, tree, another
  fruit tree, sprinkler, machine, crop or forage item in its 3x3. Planting needs
  no other tree in the 3x3. Fall trees are not sold until fall exists.
- Farm cave mark: 25,000g of total earnings over the whole game.
- Fruit bats: each night an empty cave gets no fruit 48 percent, 1 fruit 25,
  2 fruit 13, 3 fruit 7, 4 or more 7 (about 1.06 a night). Fruit stays until
  picked and takes space, so a full cave spawns less. The cave has 50 floor
  tiles. Each fruit gives 7 foraging experience.
- Mushroom cave: six boxes, each makes a mushroom every second day, always
  normal quality, 5 foraging experience each. Stardew's chances are common
  70 percent, chanterelle 7, red 12, morel and purple 2.5 or less. Which of
  these we have is open until the forage list is checked. Stardew gives a free
  dehydrator, which we do not have, so the reward is open.
- Machine times are Stardew's minutes. A machine counts 1,600 minutes a day, the
  1,200 awake plus 400 overnight (this is what makes Stardew's 10,000 minute
  wine 6.25 days). This is derived, so check it against play.
  - Preserves jar: jelly and pickles 4,000 min (2.5 days).
  - Keg: wine 10,000 min (6.25 days), juice 6,000 min (3.75 days), beer 1,750
    min (about 1.1 days), mead 600 min.
  - Bee house: honey every 4 nights, none in winter (the timer runs, the honey waits for spring), flowers within 5 tiles
    change it.
- Artisan sell prices: jelly and pickles 2 x base price + 50, wine 3 x base,
  juice 2.25 x base, beer 200g, mead 300g. Wild honey 100g. Flower honey by
  flower: tulip 160g, blue jazz 200g, sunflower 260g (spring and fall),
  summer spangle 280g, poppy 380g, fairy rose 680g. Our flower set is open,
  so each of ours takes the nearest Stardew value. The Artisan profession adds
  40 percent later (`23_animals.md`).
- Charcoal kiln: 10 wood for 1 coal in 30 minutes. Seed maker: 20 minutes, and
  it gives 1 to 3 seeds of the input crop, 2 on average. It takes crops and
  four forage items, not fruit tree fruit. Stardew's rare mixed and ancient
  seed results are left out. Both from the saved Charcoal Kiln and Seed Maker
  pages.

## Machines, build 7 (2026-11-07, ours, placeholders)

Source: `24_processing_and_cooking.md`, `34_crafting.md`. Code: `processing.ts`,
`artisan.ts`, `machines.ts`. Times and artisan prices are the Stardew numbers in
the farm growth section above; these are the rest.

- Machine time is 1,600 minutes a day (the clock's 1,200 awake plus 400
  overnight), so a batch finishes overnight. Bee house: honey every 4 days
  (6,400 machine minutes), 100g, none in winter (the timer keeps running; a batch done in winter is ready on the first day of spring).
  Flower honey waits for a flower set.
- Kiln: 10 wood for 1 coal, 30 minutes. Seed maker: crops only for now (no wild
  seeds item yet), 1 to 3 seeds rolled when the batch starts, 20 minutes.
- Jar and keg take fruit or vegetable. Fruit is melon, tomato, hot pepper, and
  the wild grape, spice berry and salmonberry. Every other crop is a vegetable.
  Jam and wine from fruit, pickles and juice from vegetables. Honey goes to the
  keg for mead (600 minutes, 300g). Beer from wheat and pale ale from hops are built (`processing.ts`).
- Each input makes its own good (`melon-jam`, `parsnip-pickles`), priced from its
  own base: jam and pickles 2 x base + 50, wine 3 x base, juice 2.25 x base
  rounded down. A bundle slot such as "Any jam" takes every one.
- Machine sell prices: kiln 100g, jar 150g, bee house 200g, seed maker 200g, keg
  250g.
- Craft costs are note 34's. Sources: kiln Foraging 2, bee house Farming 3, jar
  Farming 4, keg Farming 8, seed maker Farming 9 (Stardew's; the bundle 4 source
  is in the data for when that bundle exists), basic fertilizer Farming 1, basic
  retaining soil Farming 4.

## Animal-goods machines (2026-11-08, ours, placeholders)

Source: `24_processing_and_cooking.md`. Code: `processing.ts`, `artisan.ts`.

- Times (Stardew's minutes): cheese press 200, mayonnaise machine 180, loom 240,
  oil maker 360 for a truffle and 1,000 for corn. One input, one output.
- Goods: cheese 300g (milk 125), goat cheese 540g (goat milk 225), mayonnaise
  150g (egg 50), duck mayonnaise 285g (duck egg 95), cloth 470g, truffle oil
  1,250g (truffle 625), oil 100g. Quality is ignored, except wool.
- Cloth: one wool makes 1 cloth, or 2 with a chance by wool quality: normal 0,
  silver 25 percent, gold 50 percent. Moonwool is not loomed yet.
- Machine sell prices: cheese press 200g, mayonnaise machine 200g, loom 250g,
  oil maker 300g.
- Craft costs: cheese press 45 wood, 45 stone, 1 copper bar; mayonnaise machine
  15 wood, 15 stone, 1 quartz crystal, 1 copper bar; loom 60 wood, 30 fiber, 1
  sap; oil maker 50 wood, 10 coal, 1 gold bar (Stardew's lists with our items
  swapped in). Sources: farming 2 (mayonnaise), 6 (press), 7 (loom), 8 (oil
  maker), and bundles 11, 21 and the Lamplighter's for the press, loom and oil maker (note 148).
- Bundle 11 (Animal Goods, larder): 4 of egg, duck egg, milk, goat milk, wool.
  Bundle 21 (Weaver's, hearth): 8 wool and 20 fiber.

## Cooking (2026-11-08, ours, placeholders)

Source: `24_processing_and_cooking.md`. Code: `cooking.ts`, `meals.ts`, `src/content/dishes.json`, `src/content/meal-effects.json`.

- One cook turns the ingredients in the pack into one dish, with no time. Quality is ignored.
- Prices (2026-12-30): a dish sells for at least its ingredients' worth plus a quarter, rounded to 10. A dish already above keeps its price. A test holds this.
- Fried egg (egg) 75 energy, 60g, known at the start. Baked potato 90, 100g, farming 1. Garden salad (leek, dandelion) 110, 130g, foraging 1. Hearty omelette (2 egg, milk) 125, 280g, farming 2. Mushroom stew (2 field mushroom, potato) 150, 200g, foraging 2. Cheese melt (cheese, potato) 160, 480g, farming 3. Mayonnaise slaw (mayonnaise, kale) 140, 330g, farming 4. Pumpkin soup (pumpkin, milk) 200, 560g, farming 5.
- Supper recipes changed 2026-12-30, one of each: Bramwell's potato and wheat, Korvi's field mushroom and milk, Marl's potato and wild garlic, Hester's cheese and wheat, Tilda's field mushroom and kale, Toby's apple and wheat.
- Effects last 6 game hours (360 minutes) of the day they start.
- Food: tools 25% less energy; walk 15% faster; 1 crop harvest in 5 a grade better; 1 forage in 5 gives a second; fish bar 25% wider (ours, "easier to land"); 1 ore node in 5 gives one more; hit 15% harder; Defense +3; 30 more health; luck one day-luck step up.
- Drinks: walk 10% faster; tools 15% less energy; luck one day-luck step up.
- Food and drink stack: walk factors multiply, energy savings multiply, luck steps add (also past very good). The forage chance joins with Gatherer's into one second find, never a third.
- Tools are the hoe, can, axe, pickaxe and rod.

## Desktop mouse (2026-11-02)

Placeholders, not checked against Stardew (`46_desktop_mouse.md`).

- Aim reach: 1 tile, Chebyshev (`AIM_REACH` in `src/core/aim.ts`, tool reach 1, #547). A cursor
  within it aims at the cursor tile, else at the neighbour toward it.
- Wheel step: 100 wheel units make one slot step (`WHEEL_STEP` in
  `FarmScene.ts`), one notch of a mouse wheel.

## The road trader (decided 2026-11-06, ours, placeholder)

Source: `57_the_outpost.md`.

- Visits on Wednesday and Saturday, 4 to 6 items a visit, priced at 1.5 times
  sell value.

## The mines, first part (built 2026-11-07, ours, placeholders)

Source: `22_mines.md`. Code: `mines.ts`, `mining.ts`, `rocks.ts`, `ore.ts`.

- Floor: 20 by 14 tiles, 6 to 9 single pillars, 12 to 16 rocks, made fresh each
  day from a seed of the day and the floor. 1 floor in 4 shows its ladder.
- Rock mix on floors 1 to 40 (band 1): 22 percent copper nodes, 6 percent iron
  from floor 26, 8 percent coal, the rest stone. Bands 2 and 3 are in
  `mine-bands.json` (floors 41 to 80 and 81 to 120, 120 floors in all). Swings to break at the basic pickaxe: stone 2, copper 3, coal 3.
- Drops: stone 1 or 2; copper 1, with a 25 percent (+3 per mining level) chance
  of 2 or 3; coal 1, 30 percent chance of 2. Prospector adds 1 at 25 percent.
- Ladder odds: 1 percent, +0.5 percent per miss, cap 25 percent. The last rock
  on a floor always hides it. Floor 120 has none.
- Rare creatures (Golden Gloop, Glimmer Nibbler, Ember Lantern): a dry streak per band,
  checked once per creature spawned on a new floor, 0.2 percent, +0.05 percent per miss,
  cap 3 percent, reset on a spawn. Gilded jelly sells for 300g.
- Dangerous mode (floor 120 lever): creature health x3, creature hits x2.5 (rounded),
  creatures a floor x1.5 (rounded), +1 ore a node, drop chance x1.5 (cap 1).
- Pickaxe swing: 2 energy, less 0.1 per mining level, never under 0.5. XP per
  rock: stone 2, copper 5, coal 4.
- The farm has 16 stone rocks. Some return on day 1 of spring, summer and fall (`debris.ts`, see "Special Orders and seasonal debris").
- Prices: stone sells 2g, coal 15g (smith 50g), copper ore 5g (25g), iron ore 10g
  (50g), gold ore 25g (100g), bars 60g, 120g and 250g. Smelt: 5 ore and 1 coal,
  30 minutes, 2 hours and 5 hours of game time. The furnace takes up to 5
  batches of one bar and works through them one by one (`FURNACE_HOLDS`, note 148;
  Stardew's holds one).
- The furnace gift needs 1 copper ore handed over once, and comes the next
  morning.

## Placeholder check against the saved wiki pages (2026-11-08)

Compared the "from memory" rows above with the saved Spring, Summer and Fall
Crops pages, Skills, Inventory, Gold, Tools, Minerals and Artisan Goods pages.
Reference only, nothing copied (ADR 0002).

Checked, so "from memory" can become "checked":

- Crop days, seed price, sell price and regrowth for parsnip, potato,
  cauliflower, melon, tomato (regrows every 4, the line above was missing it,
  the data already had it), radish, green bean, kale, garlic, hot pepper, corn,
  red cabbage, wheat, pumpkin, eggplant, cranberry, artichoke and beet.
- Crop energy for all of those, including melon 113, hot pepper 13 and
  cranberry 38.
- Total XP per level: 100, 380, 770, 1300, 2150, 3300, 4800, 6900, 10000,
  15000. Forage pickup is 7 XP.
- A new game starts with 500g. Backpack 12, 24 (2000g) and 36 (10000g) slots.
- Hoe tiers cost 2000g, 5000g and 10000g (copper, steel, gold). Stardew adds
  bars and a fourth grade at 25000g, ours is decided in note 44.
- Quartz sells for 25g. Quality multipliers: silver x1.25, gold x1.5, iridium
  x2 (ours stops at gold, plus Hearthsilver, note 22).

Differences, none of them a bug:

- Stardew holds garlic, red cabbage and artichoke back to year two. **Changed 2026-11-24 (owner, note 112):
  ours are held back too.** Before that, ours were
  open in year one. Already decided for red cabbage and artichoke above, and
  garlic follows the same rule. Garlic is the cheapest of the three and
  changes little.
- Stardew's second seed shop (JojaMart) charges more for the seeds seen on the
  pages (eggplant 25g against 20g). We have one shop.

Still unchecked, saved pages do not hold them:

- Energy per swing (the Proficiency page is not saved), and the harvest XP
  formula. Ours: `2 - 0.25 * tier - 0.1 * level` and `16 * ln(0.018 * price + 1)`.
- Sweet potato (fall, 10 days, 60g seed, 160g), forage energy values and
  the late-sleep penalty steps. Ask the owner to save the Sweet Potato, Proficiency
  and Experience pages if they matter.
- Fruit energy per fruit (SC-66) and the Grange bands (SC-53), already in the
  register.

## Open questions for playtests

First answers are in `08_playtest_personas.md`: 500g is far more than enough
(a parsnip returns 35g on a 20g seed in 4 days) and an expert finishes all five
bundles on day 41 of 56.

- Is 14 real minutes a day too long on a tablet?
- Does energy set the pace, now that forage is plentiful?
- Is 500g enough to start, and do the later crops pay back their seed?
- Can all five bundles be finished in the two seasons?

## Farm types (build 9, placeholders, ours)

Source: `src/content/farm-types.json` and the farm map JSON.

- Woodland farmland: 40 soil tiles (8 by 5) against Standard's 96, about 42
  percent. Trees: 52 hand-free points on grass, none on the soil, none in the
  clearings. Rocks: 10 (Standard 16). Pond radius 2.4 (Standard 3.2).
- Forage clearings: 3 circles, radius 3.2, with 24 forage spots in all
  (Standard has 14, across the whole map). Forage uses the valley tables.
- Large stumps: 6 fixed spots, 3 tiles apart. A chop takes a stump's swings plus 3
  (7 with a copper axe, which it needs), gives 2 hardwood (2026-11-07, was 8 to
  13 wood as a stand-in) and 3 foraging XP. A chopped stump stands aside and regrows after 4 days. It
  blocks movement only while whole and never spreads seeds.
- Mixed seeds: sell 5g. A weed with no fiber (50 percent chance of fiber, as
  before) drops one at 5 percent on Standard (note 29) and always on Woodland. A mixed seed plants a random crop that
  suits the season.
- Starting kit: the same on both types (15 parsnip seeds, 500g).
- Woodland Bundle (50 wood, 50 stone, 30 fiber): wood is plentiful. Fiber is
  unchanged (half of cut weeds), but Woodland has 40 soil tiles to grow weeds
  on, so the 30 fiber may be slow. Needs a playtest.

## Hats and festival counters (build 8, placeholders, ours)

Source: `src/content/hats.json`, `src/content/festivals.json`.

- Hats: 40 now in `hats.json` (this paragraph describes the first four), drawn as
  a coloured block on the player. The Parade
  Ribbon is free, given the first time the player goes to the Hat Parade. The
  Straw Boater (300g), Feathered Cap (500g) and Wool Beret (400g) sell at the
  parade's counter, once each. The counter only opens after the player has gone
  in. Stardew's hat prices run from 1,000g up (note 10), so these are low on
  purpose. The hatter and achievement hats are built since (`achievements.ts`).
- Built since (audit 2026-11-10): Harvest Showing (fall 9, showing and token
  counter), Hollow Eve (fall 21, maze), Frostday (winter 8) and Midwinter Feast
  (winter 25), each with a counter of hats and furniture. Only Cake Day and
  Lamplight Evening still have an empty counter.
- Seedswap Fair (spring 21): the counter sells mixed seeds at 20g each, no
  limit. Mixed seeds sell for 5g, so this is a cheap way to try a random crop.
- Cake Day (summer 8) and Lamplight Evening (summer 24): in the calendar with
  a blurb and an empty counter. Their content waits for a note.

## Furniture (build 8, placeholders, ours)

Source: `src/content/furniture.json`, `src/core/furniture.ts`.

- 28 entries now in `furniture.json` (the first ten are described here; the
  rest are festival pieces, winter pieces up to the 520g pine wardrobe, the
  2,000g workbench and the 200,000g Furniture Catalogue).
- The first ten were one tile pieces (stool 60g, chair 90g, mat 80g up to armchair 400g).
  Prices are placeholders, well under Stardew's. Two are rugs, which can be
  walked on. No stacking, no multi tile pieces.
- The carpenter shows 4 of the 10 each day, a hash of the day number, the same
  all day. The pool is only 2.5 times the stock, so it repeats soon.
- Furniture is a backpack item with no sell price and cannot be sold or shipped.
  It is placed with Use in the house and taken up with Action or the hand.
- A house upgrade moves pieces to the new map at the same tile if it is open,
  else into the pack, else a stash that empties into the pack when room opens.
- The Furniture Catalogue is built: 200,000g at the carpenter once the house is
  tier 1, placed in the house, and Action on it gives copies of catalogue pieces
  at 0g (`furniture.ts`).
- Wallpaper and floors are built (`decor.ts`). Not built: bundle furniture
  rewards (no bundle names one yet).
- Per-people catalogues (note 130 F6b, placeholders, bought once, after house
  tier 1): Brimmer
  200,000g (the original), human country 100,000g (Outpost traders), elf
  150,000g (healer), dwarf 180,000g (librarian), wizard 250,000g (witch). The
  daily pick now draws from every style's core pieces. Note 132 moves the four
  non-Brimmer catalogues to their sellers (furniture corners); the carpenter
  keeps only the Brimmer one.
- The four furniture corners each sell their style's core set at the pieces' own prices (note 132
  ruling 5), and the carpenter lists the Brimmer core set the same way.

## Dehydrator (build 5, 2026-11-07, note 66, placeholders)

- Recipe: 30 wood, 5 stone, 1 iron bar, learned at Farming level 4. Machine
  sell price 300g.
- Takes 5 of one fruit or edible mushroom (wild fruit, crop fruit and tree
  fruit count; vegetables and plain forage do not). Done the next morning
  (1,600 machine minutes). Input quality is ignored, output is normal.
- Dried good: price 7.5 times the base plus 25g, energy 3 times the base
  (Stardew's rule, from the saved Artisan Goods page).
- Edible mushrooms: field mushroom, morel, chanterelle, snowcap and cave
  mushroom (`mushroom` flag in `forage.json`).

- Quartz (built 2026-11-07, placeholders): a crystal node is 6 percent of rocks
  on every mine floor (`QUARTZ_SHARE`; it was floors 1 to 10 in the first build), breaks in 1 swing, drops 1 quartz crystal, gives 3
  mining XP and sells for 25g (Stardew's quartz price, from memory).

- Mine camp chest (built 2026-11-07, placeholders): on every 10th floor, it gives 2 coal, a band ore (copper 3, iron 3, gold 2,
  `campGiftOre` in `mine-bands.json`) and one of a quartz crystal,
  5 stone or a cave mushroom (by the day) once a day, and nothing can be put in.

- Geodes (built 2026-11-07, placeholders): a geode node is 5 percent of rocks on
  every floor (`GEODE_SHARE`; floors 1 to 10 in the first build), takes 3 swings at the basic pickaxe, gives 4 mining XP and sells
  for 50g. The smith cracks one for 25g. This is the first-build table and is superseded: `src/content/geodes.json` now
  has four geode kinds (geode 50g, frozen 100g, magma 150g, omni 300g from floor
  21) with a pool per floor band of ores, minerals, artifacts and foraged
  finds (note 69). The gem and found thing names and prices are placeholders. A Rockhound gets an extra geode from
  5 percent of plain rocks.

## House upgrades (build 2026-11-07, note 41 and 68, placeholders)

Source: `src/core/house.ts`. All three are Stardew's prices, untuned.

- Tier 1: 10,000g and 450 wood.
- Tier 2: 65,000g and 100 hardwood, as Stardew (changed from a wood stand-in on
  2026-11-07, note 43). A tier 2 order already paid in wood is unaffected.
- Tier 3: 100,000g, no wood. Adds the cellar stairs flag only (`houseHasCellar`,
  the cellar is #282).
- Each tier needs the one before it, one order at a time, three working days
  (a festival morning does not count).
- Tiers 2 and 3 are probably out of reach in two seasons. Tune after a playtest.

## Special Orders and seasonal debris (built 2026-11-07, note 65, placeholders)

Source: `src/core/orders.ts`, `src/core/debris.ts`, `src/content/orders.json`.

- Board opens Fall 2, year one (day 58). Two orders on the board, one new pick a
  week, one new order accepted a week.
- Bumper Harvest: ship 100 of one crop in its season, 28 days, 1,500g, repeats.
  First reward a big chest (stands in for a second shipping bin).
- Fine Vegetables: ship 25 gold quality vegetables, 28 days, 1,000g, repeats.
  First reward the dehydrator recipe.
- Too Many Fish: 10 of one in-season fish, 7 days, 800g, repeats. Still Waters: 20 fish of one water, 7 days, 1,200g, repeats. Cave Patrol: 35 of one creature kind, 7 days, 1,500g, repeats. Placeholders; first rewards are recipes (charcoal kiln, recycler, seed maker).
- Debris on day 1 of spring, summer and fall: up to 8 rocks, up to 8 twigs, a
  10 percent chance of one stump, standing cap 25 rocks and 25 twigs, none in
  winter. A twig gives 1 wood. The grass spread rate is not set (no grass).
- Check in play: the steady wood and stone supply against note 43's wood economy.

## Request board (built 2026-11-08, note 50, placeholders)

Source: `src/core/quests.ts`, `src/content/requests.json`.

- A day posts a request with an 80 percent chance (SC-27, unchecked). None on
  day 1. Half of them are deliveries. 2 days to finish: the day posted and the next.
- Delivery pays 3 times the normal quality sell price times the count (Stardew).
- Gathering pays 2 times the normal sell value of the count (ours, untuned).
- Counts: delivery crops 2 to 6, forage 2 to 5, wood or stone 10 to 30. Gathering
  forage 3 to 8, wood, stone or fiber 10 to 40.
- Errand achievements: 10 requests (Spotted Bow hat 1,000g, 500g letter) and 40
  (Hen Mask 2,000g, 2,500g letter), as note 38.

## Cask and dye vat (#602, 2026-11-09, note 24, placeholders)

- Cask: 40 wood, known at the cellar stairs (tier 3), sells for 200g, holds one
  good, at most 33 in the cellar. Wine reaches silver at 14 days and gold at 28,
  mead at 7 and 14, cheese and goat cheese at 3 and 7 (Stardew's, checked on
  the saved Cask page 2026-11-08, SC-82).
- Dye vat: 40 wood, 10 stone, 10 fiber, from the Dyer's bundle only. Sells for
  250g. One input, one dye, 1 day (1,600 machine minutes). Every dye sells for
  120g. Dyer's bundle: 4 of daffodil, sweet pea, red cabbage, cranberry, bramble
  berry, crocus, in the Guests' Board room (moved from the Hearth 2026-11-10, as
  notes 16 and 63 have it).
- Homeward pin (2026-11-09, #641, placeholder; lowered 2026-12-30, note 155): 1,000,000g at Thalwen's stall, one only,
  cannot be sold back. Half of Stardew's Return Scepter at 2,000,000g (saved Krobus
  page), so year 1 is unlikely (note 09). Not gated at 3 hearts until friendship exists.
  Its use (home, never used up) and the charm recipes at Foraging 6 to 8 are in note 156.

## Placement, bombs and Forge stock (decided 2026-11-12, notes 88 and 89, placeholders, mostly built)

- Bombs (Stardew, from memory, SC-149): cherry bomb radius 1, bomb 2, mega bomb 3. Fuse 1.5
  seconds. Damage to monsters 15, 30, 50; to the player 10, 20, 30 percent of maximum health,
  never lethal. No mining experience. Forge prices 450g, 1,000g, 1,600g (saved Dwarf page).
- Light radii in tiles: torch 3, campfire 4, brazier 4, lamp-post 6, worn light ring (bundle
  20) 5. Fixed glow, no fuel (SC-128).
- Light recipes (placeholders, built 2026-11-12): torch (makes 3) wood 1 and sap 2, known
  from the start; campfire wood 10 and stone 5, from the start; wood brazier wood 20 and
  sap 5 at Foraging 2; stone brazier stone 20 and coal 3 at Mining 2. Lights are not sold.
- Lamp-post recipes (note 34, built 2026-11-12): wood lamp-post 50 wood and 1 battery pack at
  Farming 7; iron lamp-post 1 iron bar and 1 battery pack at Farming 9. Radius 6, farm only.
- Bombs built 2026-11-12 (`src/content/bombs.json`): fuse 1.5 s, ore gates reuse the spawn
  `minLevel`s (iron 2, gold 5, Hearthsilver 8), a lit bomb goes off at once on leaving the map.
- Forge goods built 2026-11-12: Digger's toffee gives 100 energy; Garlic ward oil calms monsters that
  live only in bands 1 and 2 (`OIL_TIER` 3) until the next morning.
- Heater: 2,000g at the ranch shop (`HEATER_PRICE`, `items.ts`), covers the whole building on winter nights (SC-131 and SC-149 done).
- Forge: Healing flask 2,000g (health to full), Digger's toffee 1,000g (100 energy), Oil of
  Garlic 3,000g (monsters below a tier ignore you for the day).
- Lightning rod: a strike yields a battery pack, 500g.
- Lightning rod recipe (note 34, built 2026-11-12): 1 iron bar, 1 quartz crystal, 5 bat wing at
  Foraging 6. The pack waits on the rod until Action takes it; no new numbers.
- Pond fish, the Fernscale: base price 750g, a hard bar (note 21).
- Elderfruit: +34 maximum energy, seven sources, eaten on receipt (note 39).
- Elderfruit placeholder prices: Harvest Showing counter 2,000g (once), hermit 20,000g (once); emberseed 14 days to grow (note 39).

## Marriage (slice 1, 2026-11-14, note 12, placeholders)

- Candidate thresholds: the bouquet (courting) at 8 hearts, the promise token (proposal) at
  10 hearts. Wedding 3 days after the proposal. Constants in `src/core/marriage.ts`.
- Heart cap: 10 until married, 14 once married (`heartCap` on each candidate row in
  `villagers.json`; the 8 and 10 caps before and after the bouquet stay in `friendship.json`).
- Promise token: 5,000g at the rainy day seller. Divorce fee: 50,000g, player-only.
- Spouse perk: a one-off item at 12.5 hearts (Stardew gives a Stardrop there, from memory).
- Children: at most 2 per farm (`MAX_CHILDREN`, the nursery's two beds, kept in slice 5).

## Courtship to wedding (slice 2, 2026-11-14, note 12, placeholders)

- Wildflower bouquet: 200g at the general store (Stardew's bouquet is 200g, from memory).
  Promise token: 5,000g, only from the rain peddler. Both are data in `src/content/courtship.json`.
- Rain peddler: stalls on rain and storm days, 9:00 to 20:00, on the Hearthwell square beside
  the road trader's yard. Sells one token at a time.
- Wedding: the morning of the third day after the token. A festival day or a rain day puts it off
  one day at a time. The wedding day is free; the spouse room appears at once.

## Spouse life (slice 3, 2026-11-14, note 12, placeholders)

All in `src/content/spouse.json`. Chores run on the morning after the night, from the morning
after the wedding. They never fail for a late or absent player and never repair.

- Day: wake 6:00, chores 6:30, breakfast 7:30, leave not before 7:45 (walk time by area of the
  first work stop: Hearthwell 30 min, Forest and delta 40, Mountain and beach 50, Quarry and
  mines 60), work stops of the old route from 9:00 to 17:00 with home stops dropped, evening at
  the outside corner in fair weather (room in rain, snow and winter) from 18:00, room from 21:30,
  bed 22:00. Rain, a closed counter day and festivals keep the spouse at the farm.
- Waters 4 to 6 crop tiles nearest the house door, within 12 tiles, growing seasons only, dry
  mornings only (rain waters all). It never waters a full field, so a big farm still needs the player.
- Feeds all animals once a day with hay from the silo only (not the pack). It costs hay, and with
  an empty silo the animals stay unfed. Note 23: "a spouse feeds hay only".
- First kiss of the day: +50 energy (about a fifth of 270). Stardew restores exhaustion and the
  amount is not checked (SC-180). Later kisses the same day do nothing.
- 12.5 hearts (3,125 points): one elderfruit, once per save, eaten on receipt (note 39 source 3).
  If the pack is full it waits for the next morning.
- Spouse gifts: one a day, no weekly limit, gains and losses halved (note 61).
- Jealousy: one line, no friendship change.

## Divorce (slice 4, 2026-11-14, note 12, placeholders)

- Fee: 50,000g (`DIVORCE_FEE`), paid when filed at the hall ledger, handed back if cancelled before
  the day ends. Takes effect the next morning (`divorceMorning`, called from `sleep()`).
- Friendship stays at the old points. The cap drops to the pre-marriage 10 hearts without clamping
  points down (`Friendship.setExes`). An ex can be courted again (note 12). The ex visits the children on the last day of the week, 10:00 to 15:00.

## Children (slice 5, 2026-11-14, note 12, placeholders)

All in `src/content/children.json`.

- The ask: after bed, once the nursery exists (house tier 2), at least 7 days after the wedding.
  "Not now" (or a yes) waits 7 days before the next ask, so it is never pressed (`ASK_GAP_DAYS`).
- A yes brings the child 3 days later (`ARRIVAL_DAYS`).
- Stages by age in days: baby 0, toddler 14, child 42. Bedtimes 22:00, 20:00, 21:00.
- Talk: +20 points (the villager talk value) once a day, cap 10 hearts, own counter.
- Names: Wren, Pip (placeholders, one per slot).

## Water in the can (2026-11-16, note 103, placeholders)

| Number | Value |
| --- | --- |
| Can capacity per tier (basic, copper, steel, gold, top) | 40, 55, 70, 85, 100 |
| Water used per watered tile (soil or pot) | 1 |
| Refill | at any water tile, a new day, or collecting an upgraded can |

## Grass and the scythe (2026-11-16, note 103, placeholders)

| Number | Value |
| --- | --- |
| Grass tiles on a new farm (scatter over free tillable tiles) | 40 |
| Grass tiles scattered on day 1 of spring, summer and fall | 30 |
| Grass spread a night, per free edge of a grass tile (none in winter) | 2 percent |
| Winter day 1 | clears all grass |
| Hay from a cut grass tile, into the silo | 50 percent (Stardew, SC-190 to check) |
| Scythe energy | 0, one hit, not upgradable |

## Winter Night Market stalls (built 2026-11-16, note 14, placeholders)

All in `src/content/night-market.json`. Open 17:00 to 24:00, Winter 16 to 18.

- Lantern stall: snow lamp 220, winter wreath 200, warm rug 200, hanging planter
  210, lantern string 500, frost-glass candle 600, pine garland 700, sleigh bench 1,000.
- Curio stall: market fireplace 15,000 on all three evenings; evening 2 adds spring
  seeds at shop price; evening 3 adds a fireside chair 420 and a frost shelf 380.
- Road trader: 4 to 6 winter goods per evening, seeded by the day, 1.5 times sell value.
- Hat-maker: one hat at 1,200, nine hats over three years (year 1 evenings 1 to 3 are the
  first three, and so on).
- Crowd: 18 people stand at their spots only inside their window (children 18:00 to
  20:00, Hattie 18:00 to 24:00, the rest 18:00 to 22:00 with the exceptions in note 14).

## The pet (note 122, settled 2026-12-04, rules built in `src/core/pet.ts`, no scene or art yet)

Arrival the first morning without rain from day 3. Friendship 0 to 1,000: +12 for the
first petting of a day, +6 the next morning for a bowl filled the day before (not on a
rainy morning), no loss for neglect (Stardew's numbers). Gifts at 1,000 only: 20 percent
on the first petting of a day, one item from the kind's list (placeholder lists in note 122).

## Night colour and depth (note 129, built 2026-12-12, placeholders)

- Depth: 0 until nightfall minus 60 minutes, smoothstep to 0.6 at nightfall plus 60, then
  linear to 1.0 at 02:00 (`nightDepth`, `src/core/clock.ts`).
  Ruled 2026-12-12, build pending (note 129 ruling 4): the fade starts at 18:00 spring and
  summer, 17:00 fall, 15:00 winter, rises to 1.0 over about 285 minutes, then holds flat.
  Rain night colour (note 129 ruling 8, pending): red 0.18, green 0.22, blue 0.32.
  Rain day cast (note 129 ruling 9, pending): red x 0.73 - 29, green x 0.79 - 3, blue x 0.78 + 52.
- Colour at full night, multiplier on day: red 0.13, green 0.09, blue 0.30 (`NIGHT_MULT`),
  scaled by depth as `1 - d * (1 - m)`.
- Mine floor: constant depth 0.55 (`MINE_DEPTH`), same colour. An owner-look item.
- Pool: full lift inside 0.35 of the radius, smoothstep to 0 at the radius; warm white
  (255, 245, 180). Lamp halo: sigma 0.45 tile, (255, 225, 160), alpha 0.55 times
  `min(1, depth * 1.5)`.

## Night and light (notes 129 and 131)

Built numbers (`src/core/clock.ts`), all placeholders:

- Fade start 18:00 spring and summer, 17:00 fall, 15:00 winter (`NIGHTFALL` is an hour later).
  `nightDepth` eases to 1 over 285 minutes from the start, then holds flat to 02:00.
  Music, windows, lamps and the pet all key on `nightDepth` (note 129 ruling 10): music night from 0.5
  (`MUSIC_NIGHT_DEPTH`), windows glow from 0.05 to full at 0.3 (`WINDOWS_LIT_DEPTH`), the pet goes in at
  0.3 (`PET_IN_DEPTH`). `depthMinute(season, depth)` gives the clock time. Placeholders.
- Night colour at full night (red, green, blue of day): clear 0.13, 0.09, 0.30; rain 0.18, 0.22,
  0.32 (`NIGHT_MULT_RAIN`); indoors 0.37, 0.10, 1.0 (`NIGHT_MULT_INDOORS`).
- Mines (`mine-bands.json`, `mineLight`, note 129 ruling 11): a multiply colour at full strength per band,
  upper 0.35, 0.28, 0.24; ice 0.80, 0.90, 1.0; lava 0.28, 0.12, 0.55. Darker last floors: 31 to 39
  0.08, 0.08, 0.10 (shadow); 71 to 79 0.60, 0.70, 0.80 (castle, unmeasured); 111 to 119 0.38, 0.10, 0.20 (crimson).
- Light pool centre `POOL_WARM` 250, 190, 116 (note 129 ruling 12), the pool and the lamp halo.
- Indoors: 0 until the fade start, straight rise to 1 over 120 minutes, then flat.
- Lamps and lamp halos burn outdoors from night depth 0.1 (`LAMPS_ON_DEPTH`); window patches keep 0.4 of
  their strength in rain (`WINDOW_RAIN`). Both placeholders.
- Rain cast by day, outdoors only (`RAIN_CAST`): red x0.73 - 29, green x0.79 - 3, blue x0.78 + 52.

## Day luck

`src/core/dayluck.ts` (note 146 G25). Steps very poor (-2) to very good (+2). Days in each season of 28
are 3, 6, 10, 6 and 3, so the average is unchanged. Change per step: rare fish weight 10%, ladder
chance 8%, each creature drop chance 8%. A chance that a very good day would push past 1 is left
alone. The market lantern's rare fish lift multiplies on top. A food or drink luck effect adds one
step for that player only, even on a very good day ("Cooking").

## Falling rain (note 161, built 2026-12-31, placeholders)

`RAIN` in `src/core/rainfall.ts`.

- Rain: 11 drops per 100 by 100 px of the landing region, 230 px a second, slant 0.25, streak 10 px high.
- Storm: 18 drops, 320 px a second, slant 0.5, streak 12 px.
- Fall height 90 px, speed spread 12%, splash 180 ms in 3 frames at 70% of landings, rest 40 ms.
- Landing margin past the view 16 px, at most 900 drops.

## Falling snow (note 162, built 2026-12-31, placeholders)

`SNOW` in `src/core/snowfall.ts`.

- 21 flakes per 100 by 100 px of the landing region, at most 1,260.
- Sizes 1, 2 and 3 px: 20%, 45% and 35% of them, 14, 19 and 25 px a second, sway up to 2, 3 and 4 px to each side.
- Fall height 70 px, speed spread 20%, one sway 2200 to 4200 ms.
- Comes into sight over 400 ms, fades out where it lands over 700 ms, rest 40 ms. Landing margin past the view 16 px.

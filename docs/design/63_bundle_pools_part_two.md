# 63 Bundle item pools, part two, and the reward rebalance (draft)

Renamed 2026-12-30 (note 155): Magnet ring is now Gathering ring, Crystalarium is now
Crystal grower. Older entries below may use the old names.

Status: draft, 2026-11-06. The three forks below were decided with the owner.
The item lists and counts are the assistant's proposal for the owner to reshape,
and every number is a placeholder. Nothing here is built. It finishes the
pools that `35_bundle_pools.md` left open (bundles 11, 21 and 22 to 26) and
does the rewards pass of #201. Bundles 13 to 18 already have their pools in
`21_fishing.md`, and bundle 20 keeps its rule in `16_bundles.md`. Stardew's
Bundles page was read as reference only (ADR 0002). No text is copied.

## Decided with the owner (2026-11-06)

1. **Weaver's asks for raw goods.** Its reward is the loom, so it cannot ask
   for cloth. It takes wool and plant fibre, and the loom then makes the cloth
   for bundles 29 and 30. Thread is dropped (we have no thread item).
2. **Fodder takes wheat, as in Stardew.** Wheat is a new crop, summer and fall.
   It is also the grain for the hay bundle. Numbers go in `07_tuning_numbers.md`
   when the crop is built.
3. **Slice 4 stays as note 33 has it.** The Larder's last bundle, the Hearth and
   the Guests' Board all finish there. It is the slice most likely to run long.
4. (Later the same day.) **Bundle 15 gives warp totems to the Beach, as in Stardew** (the saved
   Bundles page shows a Beach warp totem as its Ocean Fish reward). The totem is
   a consumable that returns the player to the Beach. Its recipe and count are
   for the crafting note.
   Built 2026-12-30 as the Beach charm (`156_travel_charms.md`).
5. (Later the same day.) **Bundle 20 gives a small glow ring.** It is a plain light ring of radius 5
   (`37_equipment.md`), not the radius 10 glow ring of bundle 16. Rings of the
   same kind stack, so a player who has both gets the sum. The slot is built in
   slice 3, so the ring is ready when slice 4 hands it out.
6. (Later the same day.) **Bundle 29 gives a large chest.**
7. (Later the same day.) **Found things come from surface digging and the mines.** The hoe on an
   artifact spot gives a find, commoner in winter, as in Stardew (saved
   Artifacts page). The mines add ruins, quiet floors and Old Diggers.

## A rule the pools follow

A bundle must be fillable before its own reward exists. Bundle 12 already
follows this (no keg goods). The same check found two circles in
`16_bundles.md`: Weaver's (loom) and Dyer's (dye vat). Both now ask for raw
goods. Bundle 11 (cheese press) and bundle 25 (coop heater) were checked and are
fine.

## The pools

"N of M" as in `16_bundles.md`. Any quality counts. Names of dishes are ours and
are settled in the dish list later (`24_processing_and_cooking.md`).

| # | Bundle | Rule | Pool | Reward |
| --- | --- | --- | --- | --- |
| 11 | Animal Goods | 4 of 5 | Egg, duck egg, milk, goat milk, wool | Cheese press |
| 21 | Weaver's | All | 8 wool, 20 fiber | Loom |
| 22 | Cook's | 3 of 5 | Fried egg, garden stew, forager's salad, baked sweet potato, berry compote | 3 feast dishes |
| 23 | Dyer's | 4 of 6 | Daffodil, sweet pea, red cabbage, cranberry, bramble berry, crocus | Dye vat |
| 24 | Host's | 3 of 4 | Bread, honey cake, herb tea, a festival treat | Set of festival hats |
| 25 | Fodder | All | 20 hay, 10 wheat, 10 root crops (parsnip, potato, radish, beet or sweet potato, any mix) | Coop heater |
| 26 | Storyteller's | 3 of 5 | Wild ginger or snowcap mushroom (a rare herb), an old seed packet, a carved bead, a faded ribbon, a pressed flower | A keepsake from Old Greencoat |

### Notes on the pools

- **Bundle 11 needs three animal tiers.** Duck eggs need the big coop, goat milk
  the big barn and wool the deluxe tier (`23_animals.md`). Eggs and milk alone
  give two, so a player needs a big building or a second species to fill four of
  five. That is the point of the bundle. Stardew asks for large goods here. We
  take any quality.
- **Bundle 21 is the slowest to fill.** Wool comes from a rabbit (4 days) or a
  sheep (3 days), both deluxe-tier animals. Eight wool is about one animal for a
  fortnight. The two cloth bundles that follow (29 and 30) need 15 cloth, so the
  loom's output rate must be checked in a playtest.
- **Bundle 22 uses five ring 1 dishes** that any player can cook with no
  recipe from beyond the valley. Fried egg is the starting recipe, so it is a
  free fill. The four others come from the inn kitchen, friendship mail or skill
  rewards (`24_processing_and_cooking.md`). Three of five leaves a choice.
- **Bundle 23 asks for raw colour goods, not dye.** There is at least one source
  in each season (spring daffodil, summer sweet pea and red cabbage, fall
  cranberry and bramble berry, winter crocus), so no season blocks it. The
  vat's reward then turns them into the dyes bundle 29 asks for. The red cabbage
  is on bundle 8's pool too, and is not yet in `crops.json`.
- **Bundle 24's festival treat** is sold at a festival stall or prize counter.
  Skipping it still leaves three of four. Bread and honey cake need honey from
  bundle 9's bee house, so this bundle cannot finish before the bee house.
- **Bundle 25 has a spare hay problem.** Hay comes from cutting grass into the
  silo, and the keeper sells it (`23_animals.md`). Ours counts hay from the
  player's pack, so the player must take hay out of the silo or buy it.
- **Bundle 26 needs found things.** The mines note gives old tools, cups, a
  buckle and a bent key (`22_mines.md`). The carved bead, faded ribbon, seed
  packet and pressed flower are new found things. They come from ruins, the quiet
  mine floors, Old Diggers and surface digging. The surface artifact spots are
  not designed (`25_stardew_system_review.md`), and the completion tracker note
  names the items.

## The rewards pass (#201)

Each reward against the system that gives it, and the slice that builds it
(`33_build_order.md`).

| # | Reward | Arrives | Verdict |
| --- | --- | --- | --- |
| 1, 2, 3 | Seeds | Slice 1 | Fine. |
| 4 | Seed maker | Slice 1 | Fine. |
| 5 | Charcoal kiln | Slice 1 | Fine. |
| 6 | 5 forage dishes | Slice 1 | Cooking is slice 4. Until then it gives raw forage of the same worth, and the dishes come when cooking exists. |
| 7, 8 | Fertilizer | Slice 1 | Fine. |
| 9 | Bee house | Slice 1 | Fine. |
| 10 | Preserves jar | Slice 1 | Fine. |
| 11 | Cheese press | Slice 4 | Fine, animals come with it. |
| 12 | Keg | Slice 1 | Fine. |
| 13 | 30 bait | Slice 2 | Fine. |
| 14 | Lure | Slice 2 | Fine. |
| 15 | 5 warp totems to the Beach | Slice 2 | **Changed** from warp charms (decision 4). The totem recipe is for the crafting note. |
| 16 | Glow ring | Slice 2 | The equipment slot is settled (`37_equipment.md`) but combat widens in slice 3. A placeholder reward until then, as note 33 says. |
| 17 | 5 fish dishes | Slice 2 | As bundle 6: raw fish of the same worth until cooking exists. |
| 18 | 3 crab pots | Slice 2 | Fine. |
| 19 | 20 coal | Slice 1 | Fine. |
| 20 | A small glow ring | Slice 4 | **Changed** from torches (decision 5). The mines open in slice 1, so torches would arrive too late to matter. |
| 21 | Loom | Slice 4 | Fine. |
| 22 | 3 feast dishes | Slice 4 | Fine. |
| 23 | Dye vat | Slice 4 | Fine. |
| 24 | Festival hats | Slice 4 | Fine. Hats are slice 1, so the set slots into an existing system. |
| 25 | Coop heater | Slice 4 | Fine, but winter animals are slice 4 too. The heater only matters from the first winter after the coop. |
| 26 | Old Greencoat's keepsake | Slice 4 | A lore item. Its form is for the story note. |
| 27 | Crystal grower | Slice 5 | Fine. |
| 28 | Gathering ring | Slice 5 | Needs the equipment slot, which exists by then. |
| 29 | Large chest | Slice 5 | **Decided** (decision 6). |
| 30 | Letter to the elves | Slice 5 | Story only. |

### Room rewards

- **Foragers' Shelf:** Old Greencoat's herb and seed stall. Fine in slice 1.
- **Larder:** the greenhouse. Slice 4, since bundle 11 needs animals.
- **Water room:** the ferry and the cove. Slice 2.
- **Hearth:** the carts. Slice 4, because bundles 20 and 21 need oil and cloth.
- **Guests' Board:** two hearts with every villager who is not a candidate and
  whom the player has met (`61_friendship_and_gifts.md`). `16_bundles.md` still
  said "a hat standing boost", which note 61 replaced. The festival extras are
  dropped from this reward, since the hats are bundle 24's.
- **The Last Seat:** the bridge.

### Duplicates with villager gifts

None found. The furnace is the smith dwarf's gift (`22_mines.md`), and the big
furnace is a ring 2 reward. The mayonnaise machine and oil maker come from
farming levels, and no bundle gives them.

## Dependencies this creates

- **Bundles 22 and 24 cannot finish before cooking** (slice 4). Bundle 24 also
  needs honey from the bee house (slice 1) and a festival stall.
- **Wheat joins the crop list.** It is needed by bundle 25 and for flour in
  dishes later. It is summer and fall, like corn.
- **Bundle 21 and the Last Seat share cloth.** The loom's rate sets how long
  the player waits for bundles 29 and 30.

## Open

- **The found things for bundle 26.** The sources are decided (decision 7). Their
  names, spawn rates and the artifact spot design stay for the completion tracker
  note and the gathering notes.
- **The warp totem recipe and count for bundle 15.** Settled in note 156: the recipe at Foraging 6, five from the bundle.
- **Bundle counts** (8 wool, 20 fiber, 20 hay, 10 wheat) are placeholders until
  gathering and animal rates are known.
- The Last Seat numbers and the second-year rule stay in #181.

Settled with the saved Crops page (Stardew, read only): wheat grows in 4 days,
summer and fall, seeds 10g, sells for 25g. Red cabbage is 9 days, seed 100g, sells
260g. Both are in `07_tuning_numbers.md`. Stardew sells red cabbage seed only
from year two, a gate we do not copy. It is only one of Dyer's six dye goods,
so no bundle needs it.

## Decisions 2026-11-11m (owner answers)

- **Year two loses nothing.** Bundles stay open with no deadline, and year two only
  changes the festival cycle and shop stock.
- **Ring 1 ending: a scene on the bridge and a letter, then play continues.** No
  credits. The letter points to ring 2, and the completion tracker shows a marker.
  Not built.
- **Bundles 3, 6, 20, 22, 24 and 26** (absent from `bundles.json` then, all built since): Claude drafts
  each ask and reward from notes 16 and 63 for the owner to check, before any build.

Built 2026-11-11 (owner chose the rewards): bundle 3 Autumn Foraging (4 of 6, 15
beet seeds), bundle 6 Rare Finds (3 of 5, 5 mushroom stews) and bundle 22 Cook's
(3 of 5 dishes, 3 Innkeeper's roasts, a placeholder feast dish) are in
`bundles.json`. The Last Seat now needs all the other bundles (owner, 2026-11-11; 26 now, built as `opensAfter` "all" in `rooms.json`).
Bundles 20, 24 and 26 are now in `bundles.json` too, so all 30 are built. The sim bot leaves 6 and 22 unplayed.

## The ring 1 ending scene and letter (owner answers 2026-11-11)

Not built. The earlier decision stands: a scene on the bridge and a letter, then
play continues, with no credits (see "Decisions 2026-11-11m").

- **Trigger (Stardew, saved Community Center page).** The next sunny day after the
  last Last Seat bundle is handed in, the scene plays when the player enters
  Hearthwell, at any hour. Stardew's ceremony does the same on entering town. A
  rainy or snowy day waits. In a co-op game the scene plays for every player in
  the valley and the host's day counts.
- **Cast.** The whole valley gathers on the mended bridge with the hats on (note 09,
  "The ending"). Cuthbert the reeve opens it. Old Greencoat gives the speech and
  hands over the letter to the elves. The warden head stands at the edge and says
  nothing; she visits the farm the morning after the scene (note 09, stage 3).
- **Letter.** Old Greencoat's letter to the elves, bundle 30's reward item
  (note 16). It is read out in the scene and kept in the bag as a story item. It is
  a short introduction to the elves of Evenglade and says only that the road is
  open. It does not name Oriel (her own letter comes at the shrine, note 83).
- **Tracker marker.** One line in the completion tracker menu, "The road to
  Evenglade is open", shown once the scene has played. It is not counted in the
  percent.
- **After the scene.** The farm and the hall go on as before. The tracker line is
  the only new record. Ring 2 travel is the ring 2 design (#20), parked.

### Draft lines (assistant's, placeholders for the owner to reshape)

No em dashes. `{name}` is the player. The scene is short.

- Cuthbert: "Friends, neighbours, hat wearers. The Long Table is whole, and so is
  the bridge. I am told by several people that I should say something clever.
  I will let Old Greencoat do it."
- Old Greencoat: "I have crossed a good many bridges, and mended very few. {name}
  mended this one, with a good deal of help and a great deal of wood."
- Old Greencoat: "The road goes on, as roads do. Across it there are people who
  have waited a long time for a visitor. I have written them a letter. It says you
  are to be trusted, which saves you the trouble of saying so."
- Old Greencoat (handing it over): "No hurry. The river will be here tomorrow, and
  so will the bridge."

**The letter to the elves** (short, kept as an item):

> To the keepers of Evenglade,
>
> The bearer is the one who mended the bridge. Be kind to them, and feed them,
> and do not make them answer riddles before supper.
>
> Old Greencoat

Left open: which villagers stand where (spots with the Hearthwell layout, note
77; the broken bridge is at (111,62)), the hat list per villager, and the lines of
the two replies.

### Owner answers 2026-11-29 (#603)

- **Camera: pan, then hold.** The scene opens on the town square, pans east along
  the road past the gathered villagers to the bridge, and holds there for the
  speech and the letter. One move, so it reads like an arrival. (Stardew opens on
  the whole town gathered, then moves inside for the speeches, saved Community
  Center page.)
- **Hats: one signature hat per villager.** Each villager gets a hat of their own,
  worn in this scene and at the Hat Parade. Needs a hat list per villager
  (placeholder art for now). Stardew has balloons and no hat theme (saved
  Community Center page), so this is ours.
- **The player gets two replies (Stardew).** At one point in the scene the player
  picks one of two replies, and one or two lines after it differ. Stardew's
  ceremony has a two-way choice at a tense moment (saved Community Center page);
  ours stays warm, with no rival. Draft (assistant's placeholder): after Old
  Greencoat's "people who have waited a long time for a visitor", the player says
  either "I will go soon." (Greencoat: "Good. Pack something warm.") or "The
  valley comes first." (Greencoat: "Spoken like a farmer. The road will wait.").
  Either way he hands over the letter, and nothing else changes.

### Draft spots and hats (assistant's, 2026-11-29, for the owner to check)

Placeholders on `hearthwell.json`. The road runs east along rows 60 to 64 to the
broken bridge (x 109 to 113, y 60 to 64), which is walkable once mended. The
middle rows 61 to 63 stay clear from x 96 so the player can walk up. The camera
pans from the square (72,62) to hold on (108,62).

- **On the bridge, facing west:** Cuthbert (110,61), Rundahl as Old Greencoat
  (110,63). The player stops at (108,62), facing east.
- **North edge of the road, row 60, west to east:** Bramwell 98, Aurelle 99,
  Dunmar 100, Odette 101, Dorrie 102, Cordelia 103, Barnaby 104, Hattie 105,
  Podge 106, Pim 107, Fitch 108.
- **South edge of the road, row 64, west to east:** Walter 98, Hester 99,
  Alder 100, Tilda 101, Rufus 102, Linnet 103, Thistle 104, Dilly 105, Rushie
  106, Wren 107, Toby 108. The children stand nearest the bridge.
- **Visitors from outside Hearthwell, on the grass at row 65:** Rosmarin 102,
  Thalwen 103, Maren 104, Korvi 105, Marl 106.
- **Aldreth:** (108,66), by the river and apart from the crowd. She says
  nothing (as above).

**Signature hats.** Cordelia made every one of them. That is the reason the
whole valley has them, and it gives her one line in the scene. Each hat is new,
a villager-only id that no shop sells, so none clashes with the hats players
can get (the heart event ribbons, Hester's knit cap and the jester's cap stay as
they are). Placeholder art: one shape and colour each.

| Villager | Hat |
| --- | --- |
| Cuthbert | Tall reeve's hat with a brass badge |
| Rundahl | Wide green traveller's hat, the brim worn soft |
| Cordelia | Pincushion hat, bristling with pins |
| Barnaby | Plaid flat cap |
| Odette | Ledger-blue bonnet |
| Dorrie | Straw sunhat with a cherry sprig |
| Fitch | Paper crown from the shop's wrapping |
| Alder | Seed-pod wreath |
| Bramwell | Leather smith's cap, soot on the brim |
| Hattie | Kitchen kerchief with a sprig of thyme |
| Podge | Felt bowler |
| Pim | Big spotted bow |
| Aurelle | Herb circlet |
| Dunmar | Reading cap with a quill |
| Tilda | Headscarf with a wood-shaving curl |
| Rufus | Woven reed hat |
| Wren | Folded sailor hat of sawmill paper |
| Linnet | Flower clip hat |
| Thistle | Thistle-down beret |
| Hester | Lace cap |
| Walter | Old straw hat with a fishing fly |
| Toby | Acorn cap |
| Dilly | Farm hat with a hen feather |
| Rushie | Oilskin sou'wester |
| Rosmarin | Wide witch's brim with drying herbs |
| Thalwen | Travelling hood (she never takes off the coat) |
| Maren | Padded training headband |
| Korvi | Miner's cap with a small lamp |
| Marl | Flat stone-grey cap |
| Aldreth | None: her dusty courier hood, as always |

Open for the owner: the spots above, the hat list, and whether players can ever
get a signature hat (for example as a 10-heart gift).

## Bundles 20, 24 and 26 (owner answers 2026-11-11)

Built: all three are in `bundles.json` (`lamplighters`, `hosts`, `storytellers`). The asks
and rewards below are placeholders for tuning, except where marked as the owner's.

- **Bundle 20 Lamplighter's: 2 of 3 of 3 lamps, 10 oil and 20 candles.** Candles
  replace torches (owner), because torches have no design or item. The reward is
  the small glow ring (decision 5 above). A candle is a cheap craft, made from
  wax, with the recipe in the crafting note. Wax comes from the bee house
  (placeholder, to confirm) and is not yet designed as an item.
- **Bundle 24 Host's: 3 of 4 of bread, honey cake, herb tea and a festival treat.**
  The treat is whatever treat a festival stall sells, and each festival sells a
  different one (owner), so no one festival blocks it. The reward is a set of
  **3** festival hats (owner). Which three hats is open (note 10 and note 14).
  Bread, honey cake and herb tea are not in `dishes.json` yet. (Built since; the tea slot
  takes herb tea or green tea, owner 2026-11-13, note 97.)
- **Bundle 26 Storyteller's: 3 of 5 of a rare herb, an old seed packet, a carved
  bead, a faded ribbon and a pressed flower.** The four old things are dug up by
  the hoe on **artifact spots** in the valley (owner, Stardew's pattern, saved
  Artifacts page), commoner in winter, plus the mine quiet floors and Old Diggers
  (decision 7). The reward is **a small green-glass lantern**, Old Greencoat's
  keepsake (owner): a placeable furniture item that lights a house tile. It is
  the same kind of item as the `steadfast-lamp` keepsake in `furniture.json`,
  which is another keepsake, so a second one is added.

### Decisions 2026-11-12 (owner, M3b finish list)

- **Wax** comes from the bee house alongside honey (owner, recommended option).
  Stardew has no candle bundle, so there is nothing to check. Wax is a new item.
- **Old things** come from artifact spots dug with the hoe (Stardew's pattern),
  with the mine quiet floors and Old Diggers as a second route. This needs the
  artifact spot system of note 69, so it is built with it (#879).
- **Bundle 24 hats.** The owner chose Harvest Crown, Snow Cap and Holly Hat and
  left two more to us, reading the reward as "3 of 5 hats". Taken as: the reward
  is a choice of 3 from a set of 5. The two added are new hats, one per season the
  three leave bare: a spring and a summer hat (placeholders `seed-wreath` for the
  Seedswap Fair and `sun-bonnet` for Cake Day, names open). Both need a
  `hats.json` entry and placeholder art. Existing `rosette-hat` and `lantern-hood`
  are already maze and summit rewards, so they are not used. The owner can
  correct this reading.
- **Bundle 24 dishes.** Bread, honey cake and herb tea are added now as three
  placeholder starter recipes, learned at a skill level, like the first eight.

Left open: the candle recipe numbers, artifact spot numbers, the treat list per
festival, the old things' names and sell prices, and the lantern's art.

Built 2026-11-12 (#869): bundles 20 Lamplighter's (Hearth, 2 of 3: 3 standing lamps, 10 oil, 20
candles, reward the small glow ring), 24 Host's (Guests' Board, bread, honey cake, herb tea,
reward a choice of 3 of 5 hats) and 26 Storyteller's (Guests' Board, 3 of a rare herb, old seed
packet, carved bead, faded ribbon, pressed flower; reward the green-glass lantern, a keepsake
furniture item) are in `bundles.json`. A bee house batch gives one beeswax on a 50 percent roll
(`WAX_CHANCE`, placeholder). The candle is a farming level 3 recipe, 1 wax and 1 fiber. Bread (2
wheat, farming 2), herb tea (2 dandelions, foraging 2) and honey cake (honey, wheat, egg, farming
4) are in `dishes.json`. The new hats are `seed-wreath` and `sun-bonnet`. The hats are taken in
the hall from the finished bundle, one at a time (`Hall.claimHat`); nothing extra is saved, the
hats owned from the set count as the picks used. The Last Seat's `opensAfter` is now `"all"`: it
opens after every bundle in the other rooms (26). Gaps: the festival treat slot of bundle 24 is
left out (no festival treat items exist, so the bundle is 3 of 3 dishes for now), the lantern does
not yet light a tile, and the hat set has no placeholder art beyond a colour.

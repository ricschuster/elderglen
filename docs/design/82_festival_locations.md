# 82. Festival locations and spots

Renamed 2026-12-30 (note 155): Winter Night Market is now Winter Lantern Market. Older
entries below may use the old names.

Settled with the owner on 2026-11-11. This is step 2 of the layout track
(`docs/handoffs/PRIORITIES.md`, note 80 item 3, note 81). It supersedes the
note 66 addendum rule that every festival loads a decorated variant of the
Hearthwell south green: only the Harvest Showing is on the green now.

## Decisions (owner, 2026-11-11)

1. **Attendance: nearly everyone in town attends, with a few skipping
   (Stardew, from memory, unchecked).** Not the Night Market's fixed 18. Who
   skips each festival is still to design (see "To design").
2. **Only one festival is on the green.** The rest are spread over places that
   exist or are planned. Chosen: the "spread slate" below.
3. **Spots are exact tile positions** (the owner asked for this), written once
   each location's festival layout is drawn, not before. Locations first.
4. **Off-green positions for Frostday and Hollow Eve** are fixed positions,
   to be designed with their layouts.

5. **Residents (owner, 2026-11-11).** Each area resident attends the festival in
   or nearest their own area, plus the Harvest Showing: Dilly at the Seedswap
   Fair and Frostday (Forest), Thalwen and Rushie at Lamplight Evening (Beach),
   Rushie at Frostday too, and Korvi, Marl and Maren at the Showing and the
   Midwinter Feast. Rosmarin and Rundahl never come. Which exact festivals each
   resident gets is proposed here and still to be checked per festival.
6. **Nobody skips on purpose (Stardew, from memory, unchecked).** All town
   residents attend every festival. One exception: Hester goes home at 20:30 on
   every festival (bedtime, note 80).
7. **Spots run from opening to the end (Stardew, from memory).** A person
   stands at their spot for the festival's whole window, not a shorter one. The
   children leave early only at the Night Market (note 14).
8. **Fixed tiles, except the Hat Parade (owner).** Villagers stand on one tile
   per festival. At the Hat Parade they walk the parade route.
9. **Lamplight Evening is a dusk festival (owner).** Opens 17:00, closes 22:00,
   ends 23:00 (`festivals.json` still has the day hours: a build task).
10. **Frostday freezes the Forest lake (owner).** A frozen variant of the lake
    with marked ice holes; the player fishes only at the holes, from the existing
    fish list plus a festival catch. Villagers stand on the shore, a few at holes.
11. **The player walks there (owner).** No teleport from the farm. The invitation
    on the farm still says where and when, and the clock stands still on the
    festival map as built (note 66); the walk before it costs normal time. The
    way home still asks first. The note 66 built behaviour (the farm sign sends
    the player to the green or hedge) changes to a plain exit walk when the
    Hearthwell variants are built. **Joining a festival held in place (owner,
    2026-11-29, Stardew):** stepping onto the map it is held on while it is open
    joins it, and the clock stops from there, not from its clearing or street.
    Leaving that map asks first. The Night Market, an evening festival that does
    not take over the day, is not joined this way.
12. **Festival areas are shut before the festival opens (owner, 2026-11-11, a
    side point).** On a festival day the festival's place cannot be entered
    before its opening time, as in Stardew (saved Egg Festival page: entering
    the town before 9am says the event is still being set up). The exit shows
    that message and the player stays where they were. Opening times are the
    festival's own (12:00 for the day festivals, 17:00 for Lamplight). Applies to
    the Forest clearing, the Beach, the lake, the hedge and the Hearthwell
    festival areas. Open: whether a whole map is shut (the Forest, the delta) or
    only the festival zone, since the Forest and the delta are also roads to other
    places; the owner said "most" areas, so some stay open.
    **Decided (owner, 2026-11-29, Stardew):** the entrances to the festival's
    map are blocked before opening, as Stardew blocks the town entrance, not
    only the festival zone. This includes the Forest and the delta, so they stop
    being roads until opening. Not built: today only the zone is shut
    (`festivalStepShut`).
13. **Villagers are already in place at opening (owner, 2026-11-29, Stardew).**
    No walk-in from their normal place. The built pop-in already does this, so
    the "walk-in at opening" below is dropped, not left to build.

## Built 2026-11-16: the plain walk (decision 11) for the green and the hedge

The farm sign no longer opens `FestivalScene`; it says where and when (`festivalSignLine`).
Hearthwell has two exits, `to_green` (tile 70,88) and `to_hedge` (tile 104,88), gated by
`festival-gate-green` and `festival-gate-hedge` holds that `festivalGateHolds` raises only on
the day of that festival (the even-year hedge uses the hedge gate too). Walking through one
joins the festival (`walkIntoFestival`: `enterProblem` first, then `enterFestival`). The way
home still asks first. From 2026-12-25 the door rule of note 146 G24 stopped the farmer at both gates by
accident; since 2026-12-29 they are walked through again on their day (owner). Left: the Seedswap Fair, Lamplight, Frostday, Hat Parade, Cake Day
and Feast are held in place (next paragraph), so they have no exit tiles to place (closed
2026-11-18: the "Feast exit tiles" item was stale).

Built 2026-11-16 (second pass): the other day festivals are held in place (their layouts are
conditional layers on the Forest, the Beach, Hearthwell and the hall, so there is no map of
their own and no extra exit to build; the roads there already exist). Standing in today's
festival place while it is open joins it (`walkIntoPlace`, called by `FarmScene` on each new
tile), the farm sign says where (`PLACE_WHERE`), and the festival counter on those maps opens
the counter panel. The place is shut before opening by `festivalStepShut`. Not done: the
Night Market is an evening festival and never joins by this walk.

## Decided 2026-11-12 (owner)

- **A festival ends after its main event (Stardew, checked on the saved Festivals page).**
  The Seedswap hunt, the Frostday judging and the other main events end the festival, and
  the player goes back to the farm. This closes the "ends after the hunt or judging" open
  points for the Seedswap Fair and Frostday. The stalls do not stay open after the result.
- **Seedswap rival:** if the player fails the hunt, Linnet wins (Stardew uses Abigail,
  from memory, unchecked).
- **Hat Parade late join:** a player who arrives after the march has started joins at the
  tail. The villagers do one extra lap so nobody misses it. Cut-off 14:30 (owner,
  2026-11-12): a player arriving later does not join and only sees the march. Built:
  `PARADE_JOIN_CUTOFF` in `festivalroutes.ts`; `paradeLaps` gives one lap after it.
- **Hall restored (owner, 2026-11-12, built):** `hallRestored(hall)` in `bundles.ts` is
  derived, never saved: true when every bundle is done and the Last Seat is open and done.
  `FarmScene` passes it to `festivalHolds` and `festivalStepShut`, so the Midwinter Feast
  moves into the hall. `villagerNow` and `festivalWhere` take it as an option, but no
  scene calls them yet.

## Locations

| Festival | Date | Place | Notes |
| --- | --- | --- | --- |
| Hat Parade | Spring 10 | Hearthwell town square and middle street | A parade route along the street through the square |
| Seedswap Fair | Spring 21 | Forest clearing by the farmstead | Stardew's Flower Dance is in its forest (memory, unchecked). Spots drafted below |
| Cake Day | Summer 8 | The inn and its lane | Hosted by the inn keeper's family |
| Lamplight Evening | Summer 24 | The Beach at dusk | Lanterns along the shore. The elf's cottage is there. Spots drafted below |
| Harvest Showing | Fall 9 | The festival green | The only festival on the green. Judge's table and prize counter are built |
| Hollow Eve | Fall 21 | The hedge map and its entrance plaza | Villagers at the plaza booth and at the scares |
| Frostday | Winter 8 | The Forest lake, frozen | Ice fishing. Stardew's ice festival is at a forest lake (memory, unchecked). Spots drafted below |
| Midwinter Feast | Winter 25 | Inside the hall, at the Long Table once all six rooms are restored; the Hearthwell square before that | Owner, 2026-11-11. The hall fits all players with room to pass (note 81 decision 12). Stardew holds it in the town square (memory, unchecked) |

Midwinter Feast therefore needs two layouts (square and hall main room). Which
hall stage counts as restored is read from `40_hall_layout.md` when the layout
is drawn.

The Winter Night Market stays on the Hearthwell square (note 14), with its 18
spots already designed.

## What this changes

- The Hearthwell decorated variant (note 66 addendum, item 6) is now for the
  Showing, the Hat Parade and the Night Market. The others need festival
  layouts on their own maps (Forest, Beach, hall interior, inn lane).
- Players arrive from the farm to a place that may be a long walk. How the
  festival invitation sends them there, and where the eight player start spots
  stand on each, is part of each layout.
- Shop and home locking applies in Hearthwell; on the Forest and Beach there is
  nothing to lock.

## To design next (in this order)

1. Exact tiles: who stands where at each festival, once its layout is drawn.
2. The festival layout for each place, with a Tiled draft: props, the 8 player
   start spots, the prize counter or stalls, and the exact villager tiles.
3. The Frostday ice holes and the Hollow Eve positions.
4. Route data: a `festival` spot per person per festival (note 79 data shape),
   and `festivals.json` naming each festival's map.

Built status (2026-11-11): `festivals.json` has the new dates, the dusk hours for
Lamplight, the Night Market as a span (Winter 16 to 18, `lastDay`, `evening`), and a
`place` (map and tile zone) per festival, with the hall as a `placeUpgrade` for the
feast. `festivalAreaShut` (decision 12) is a pure helper, not yet wired to the exits;
it shuts only the festival zone (a placeholder for the open point). No maps,
activities or routes yet.

Wired (2026-11-11): `festivalStepShut` and `festivalShutLine` in core; `FarmScene`
blocks area exits whose entry lands in a shut zone and blocks walking onto shut
zone tiles on the same map (Hearthwell street), with a placeholder message. A
player already inside is never blocked. The hall is treated as not restored until
that is tracked. Not wired: the farm sign's direct trip to the green or hedge.

Register: SC-127 added to note 54 (which place Stardew uses for each festival,
and who skips). Check by the saved Calendar page.

## Harvest Showing spots (drafted 2026-11-11, owner answered the setup)

Place: the built `green` map (36 by 22 tiles, `green.json`). Owner answers: zones
around the table row; Cuthbert hosts and the judge stays a separate unnamed figure;
the 8 player starts are a row inside the entrance; keep the three sights and add
props plus a second attraction, a cider and pie stall run by the inn family; each
area resident stands in a zone matching their trade (Stardew, from memory,
unchecked, SC-127). Everyone stands from 12:00 to the end at 22:00, except Hester
(home 20:30).

**Built (kept):** display table (16,8), judge (19,8), prize counter (23,8), sights
(7,9) (it was (9,9), behind the cider stall's awning), (26,10), (12,16), entry (17,19), leave (17,20).

**Props (note 147 M7):** bandstand x 16 to 20, y 4 to 6; the table x 15 to 17, the prize counter x 22 to 24 and the
cider and pie stall x 9 to 11, y 12 (all block); a bench at (6,14) and (7,14); gourds, apple barrels, corn, hay
seats, lamps and strings of lanterns; two burrows at the north edge as backdrops. `scripts/maps/festivals-green-hedge.mjs`
is the record.

**Player starts:** (13,18) to (20,18), eight tiles in a row above the entrance.

**Villager tiles (a draft for the owner to check; every tile is free ground).** People stand in small groups and look
at something (`looks` in `festival-spots.json`):

| Group | Person | Tile |
| --- | --- | --- |
| Host | Cuthbert | (20,10) |
| At the table, with (16,9) left free | Odette, Dorrie, Tilda, Rufus | (14,9), (15,9), (17,9), (18,9) |
| Prize counter | Aldreth behind it, Barnaby, Bramwell | (23,7), (22,9), (25,9) |
| Cider stall | Hattie, Podge, Linnet behind it, Pim, Toby | (10,11), (11,11), (9,11), (10,13), (11,13) |
| Talking beside the stall | Cordelia, Alder | (12,11), (13,11) |
| Music, before the bandstand | Aurelle, Dunmar | (18,7), (20,7) |
| Listening from the side | Thalwen, Thistle | (14,5), (14,6) |
| Behind the bench | Hester, Walter | (6,13), (7,13) |
| Children at the gourds | Fitch, Wren | (21,16), (23,16) |
| Round the hay seats | Korvi, Marl, Maren | (27,12), (29,12), (28,14) |
| At the west gourds | Dilly, Rushie | (9,6), (10,7) |

That is 28 people: the 22 town residents (with Aldreth) and the six area
residents who attend (decision 5). Open: the stall's stock and prices, the
unnamed judge's tile (the built one stays), and whether the owner wants any
person moved.

## Midwinter Feast in the hall (drafted 2026-11-11, owner answered the setup)

Owner answers: the feast is held in the hall only when **all six rooms are
restored** (Stardew, from memory, unchecked: its festivals stay in town whatever
the community center state). Until then it is on the Hearthwell square, so for
most of a first game the square version is the one players see. The square
layout is still to design. One long table runs east to west down the middle; the
gift exchange is at the villager's seat; households sit together, children at the
west end, residents at the east end.

Place: `hall.json`, 56 by 37 tiles (the T plan, note 40 decision 9): the feast fills the great hall,
x 10 to 43, y 6 to 17, entered from the entry hall at x 22 to 31 on its south side.

**Props:** the Long Table at x 14 to 39, y 11 to 12 (26 by 2, blocks; it is also in the hall's
base collision). Bunting and candles are decoration, lantern posts at (14,11) and (39,11). The
hall scroll and reward objects stay as built.

**Player starts (8):** (23,16) to (30,16), in a row on the open floor south of the table, in
line with the entry hall. Rows 14 to 15 stay open so players can walk round the south side.

**The exchange:** the steward's letter on Winter 18 names the recipient (note
14, note 61). On the day a lit lantern hangs over their seat. Talk to them and
give a gift with the usual gift rules; the secret giver then steps forward and hands over the return gift (note 105; Cuthbert does not). Seats are fixed, so the lantern
is the only hint needed.

**Villager tiles (draft for the owner to check):** 25 people, the 22 town
residents with Aldreth, plus Korvi, Marl and Maren (decision 5). The Long Table has 28 seats: 13
on each long side at x 14, 16 to 38 (north row y 10, south row y 13) and one at each end, (13,11)
west and (40,12) east.

| Zone | Person | Tile |
| --- | --- | --- |
| Head, east end | Cuthbert | (40,12) |
| West end, children | Fitch, Wren (north); Pim, Toby (south) | (14,10), (16,10); (14,13), (16,13) |
| North side | Odette, Dorrie, Tilda, Rufus, Cordelia, Barnaby, Linnet, Thistle, Dunmar, Aurelle | (18,10) to (36,10), every second tile, in that order |
| South side | Hattie, Podge, Hester, Walter, Alder, Bramwell | (18,13) to (28,13), every second tile, in that order |
| East side, residents | Korvi, Marl, Maren | (30,13), (32,13), (34,13) |
| Standing at the hearth | Aldreth | (26,4) |

Three seats are left empty: the west end (13,11), (38,10) and the south seats at (36,13) and
(38,13). Households sit side by side (the inn, store, carpenter and retired couples, the
hat-makers) and each child is at the west end of their own side. Hester leaves at 20:30
(decision 6).

Open: the long table's art, the candle and lantern props, the return gifts
(a short list per year, note 61), and the square version.

## Midwinter Feast on the square (drafted 2026-11-11, owner answered the setup)

The version most players see, until all six hall rooms are restored. Owner
answers: a long table across the middle with lanterns, the well and benches kept
as they are, the same shape and exchange as the hall version; hours stay the day
hours (open 12:00, close 18:00, end 22:00, shops shut); no food, the gift
exchange only.

Place: the Hearthwell map's festival variant, the square x 64 to 80, y 54 to 70,
north of the middle street (y 60 to 64, kept clear). Door and shop locking as the
other day festivals.

**Props:** a long table at x 66 to 77, y 56 (12 tiles, blocks); lantern posts
at both ends; a bonfire at (72,53) on the north edge; the cart stop (66,58), the
well and benches stay. Bunting and lanterns do not block.

**Since 2026-12-25** (note 147 A6c) the props are pictures on the map's festival layers, which also do
the blocking: the table is at y 65, with a lit tree, gifts and a fire on the square. Name tags: a crowd
of more than 8 people names only the 4 nearest the player and within 2 tiles, the gift
recipient, and the person last talked to while still near (the 2 tiles came with note
147 W1, for tags covered faces and props across the ground); tags that still overlap
each other or a door or counter label stack upward (`taggedIds`, `stackOffsets`
in `src/core/labels.ts`).

**Player starts (8):** (68,59) to (75,59), in a row south of the table, clear of
the road.

**The exchange:** as the hall version: a lit lantern over the recipient's seat,
give a gift there, the secret giver hands over the return gift (note 105).

**Villager tiles (draft for the owner to check):** the same 25 people as the hall
version, 24 seats, each person seated, so Aldreth sits too.

People stand in small groups that look at something (`looks` in `festival-spots.json`, note 147 A6c).
The two rows in front of the table stay empty, so the food shows.

| Group | Person | Tile |
| --- | --- | --- |
| Behind the table | Odette, Dorrie, Tilda, Rufus, Cordelia, Barnaby, Hattie | (69,64), (70,64), (72,64), (73,64), (75,64), (76,64), (77,64) |
| At its ends | Aldreth, Korvi, Cuthbert | (64,65), (65,65), (78,65) |
| At the cauldron | Podge | (79,64) |
| By the well | Bramwell, Alder | (65,68), (66,68) |
| Either side of the tree | Toby, Linnet, Fitch, Wren, Thistle, Pim | (69,70), (70,70), (71,70), (75,70), (76,70), (77,70) |
| Warming at the brazier | Maren, Marl | (78,67), (80,67) |
| Talking on the square | Dunmar, Aurelle, Walter, Hester | (76,68), (77,68), (79,69), (80,69) |

Hester leaves at 20:30 (decision 6). Open: the well and bench tiles (the square
has none placed yet, the shell has only the town-square region and the cart stop),
and whether Cuthbert's head seat on the east edge crowds the square's east wall
(x 80) when the map is drawn.

## Cake Day on the inn lane (drafted 2026-11-11, owner answered the setup)

Owner answers: the activity is a **cake table**. The player hands in one cooked
dish, everyone tastes it, and the dish's quality sets a small friendship gain
with all attendees, once a year (Stardew's Luau is the closest, from memory,
unchecked, SC-127; the numbers are open). Set up on the Hearthwell middle street
in front of the inn. Every halfling attendee wears a food costume, and the player
can wear one too, brought from home or bought at the festival. The inn is shut,
like every shop on festival days (note 79), with its family at the table. Day
hours (12:00 to 22:00).

Place: the Hearthwell map's festival variant, the middle street x 14 to 34,
y 60 to 64 (5 tall), the inn above at x 15 to 28, y 50 to 59 with its door at
(22,59) and the entry tile (22,60) kept clear.

**Props (new):** a cake table at x 16 to 29, y 62 (14 tiles, blocks); a costume
stall at (33,61) (blocks); two benches at (31,61) and (32,61). Bunting along
the inn's front and lantern strings, decoration only. Row y 64 stays open for
walking through.

**Player starts (8):** (20,64) to (27,64), in a row south of the table. The
hand-in spot is the south side of the table at (21,63) to (24,63), kept free.

**As built (2026-12-25):** no costume is defined yet, so the stall sells nothing and says one line
(`stallLine` in `festivals.json`), nobody wears one, and the festival's text speaks of baking only.
The cake table and every festival counter close with the festival at 18:00 (`counterClosedLine`).

**Costume stall:** sells one or two food costumes (name, price and art are open,
and the costume is a hat or outfit slot, note 10). Keeper Cordelia (hat-maker).
A costume brought from home is one the player already owns; the rule that a
costume must be worn at Cake Day to count for anything is not needed, it is
only for show and for the villagers' lines.

**Villager tiles (draft for the owner to check):** the 22 town residents with
Aldreth. No area resident attends (decision 5). Every halfling wears a food
costume, the elf Aurelle, the dwarf Dunmar and the courier Aldreth do not.

People stand in small groups that look at something (`looks` in `festival-spots.json`, note 147 A6c).
The row in front of the table stays empty, so the cakes show.

| Group | Person | Tile |
| --- | --- | --- |
| Behind the table | Bramwell, Hattie, Podge, Linnet, Thistle, Odette, Dorrie | (16,61), (18,61), (20,61), (24,61), (26,61), (28,61), (29,61) |
| At its ends | Alder, Aldreth, Cuthbert | (15,62), (14,63), (30,62) |
| Tasters | Tilda, Rufus | (28,64), (29,64) |
| Bench | Hester, Walter | (31,60), (32,60) |
| Costume stall | Cordelia, Barnaby | (33,60), (34,61) |
| By the east end | Dunmar, Aurelle | (32,63), (34,63) |
| Children | Fitch, Wren, Pim, Toby | (17,64), (18,64), (31,64), (33,64) |

Hester leaves at 20:30 (decision 6). Settled 2026-11-12: cake points follow the saved Luau
scale, 60 normal, 90 silver, 120 gold per attendee, and a bad dish is just not accepted. Open: the costume items (names, prices, art, slot), whether Pim stands behind
the table with her parents (she is in the children's zone here), and the lines.

## Seedswap Fair in the Forest clearing (drafted 2026-11-11, owner answered the setup)

Date: Spring 21. Opens 12:00, closes 18:00, ends 22:00 (`festivals.json`). Stardew's
egg festival is Spring 13 (saved Egg Festival page), so ours is later on purpose,
after the first bundles (note 14).

Owner answers: the fair uses the **whole of grove G4's ground** on the Forest map
(trees around it are designed later); the mixed-seed counter stays; and there is
a **seed hunt** like Stardew's egg hunt: **50 seconds, find 9 hidden seed packets
to win** (Stardew, saved Egg Festival page: 50 seconds, 9 eggs for one player, 6
for two, 5 for three, 4 for four or more, else a villager rival wins). The prize is
**an emberseed each year (our Rare Seed, note 39), plus a hat the first time** (hat open;
decided 2026-11-13: the emberseed, Stardew, in place of a random uncommon packet).

Place: `forest.json`, the clearing x 68 to 83, y 12 to 34 (16 by 23), east of the
lake path (x 65 to 67) and west of the farmstead (x 84 and up). The farmstead road
(y 35 to 37) runs along its south edge, so players arrive from the south. Since the
Forest was reshaped (note 147 M1) the grove stands north of the clearing and stays on the day.

**Props:** the seed stall x 74 to 77, y 16 (4 tiles, blocks, the built mixed-seed
counter); two benches at (70,18) and (71,18) (block). The arch over the entry stands at
(75,36), its posts at (73,36) and (77,36) (block). Tables, crates, lamps and bunting are
decoration; their posts and feet block (note 147 W1).

**Player starts (8):** (72,33) to (79,33), a row inside the south edge.

**The hunt:** talk to Cuthbert at (75,31) to start. Packets lie on free ground in
the clearing and are picked up by walking over them (tap-to-move: tap a packet).
There are 18 packet tiles in odd years and a different 18 in even years (Stardew
changes its egg spots by year parity). Year 1 is odd. Players may start at any
time up to 17:30 so the hunt always ends before the 18:00 closing.

| Year | Packet tiles |
| --- | --- |
| Odd | (71,14), (74,12), (78,13), (83,16), (69,16), (73,18), (78,18), (81,17), (75,21), (71,21), (80,21), (77,24), (74,26), (80,25), (70,29), (76,29), (81,31), (73,32) |
| Even | (70,13), (76,12), (82,14), (72,16), (79,16), (69,19), (75,19), (81,19), (73,22), (79,22), (71,25), (76,25), (81,27), (74,28), (79,29), (69,31), (72,30), (77,32) |

**Villager tiles (draft for the owner to check; every tile is free ground):** 23
people, the 22 town residents with Aldreth and Dilly (decision 5). The rest of the
area residents do not come (Korvi, Marl, Maren: Showing and Midwinter; Thalwen and
Rushie: Lamplight; Rosmarin and Rundahl never).

People stand in small groups with a reason to be there, and look at it (`looks` in
`festival-spots.json`, note 147 W1). Nobody stands on a packet, or on the tile south of one,
where they would hide it.

| Group | Person | Tile |
| --- | --- | --- |
| Seed stall, behind it | Odette, Dorrie, Alder | (74,15), (75,15), (76,15) |
| Host | Cuthbert | (75,31) |
| At the seed sacks | Dunmar, Aldreth | (80,16), (81,15) |
| Behind the bench, and a friend | Hester, Walter, Thistle | (70,17), (71,17), (72,18) |
| Talking in the middle | Linnet, Toby | (77,20), (78,20) |
| West swap table | Podge behind it, Tilda, Hattie | (71,23), (70,25), (74,25) |
| East swap table | Cordelia behind it, Barnaby, Aurelle | (80,23), (79,25), (81,25) |
| At the seedling cart | Rufus, Bramwell, Dilly | (79,28), (82,28), (81,30) |
| Children, heads together | Fitch, Wren, Pim | (75,27), (77,27), (76,28) |

Hester leaves at 20:30 (decision 6).

Open: the rival who wins if the player fails (proposed: Linnet, who runs; Stardew
uses Abigail), the rare packet and the hat, whether the festival ends after the
hunt as Stardew's does (it ends the day at once) or the stall stays open, how
many packets multiplayer needs (Stardew's counts are above), the stall's stock
beyond mixed seeds, and the forest trees around the clearing. Not built:
`festivals.json` still says the fair is on the green, with the day hours.

## Lamplight Evening on the Beach (drafted 2026-11-11, owner answered the setup)

Date: Summer 24. Opens 17:00, closes 22:00, ends 23:00 (decision 9). Owner
answers: the activity is **lantern floating**, and the 8 player starts are at the
footbridge side with the crowd along the south shore. Stardew's Moonlight Jellies
is watch-only (from memory, unchecked, SC-127), so ours adds the player's own
lantern.

Place: the `delta` map's Beach (sand x 66 to 85, y 20 to 52, the sea from y 52).
Players arrive by the footbridge (x 61 to 66, y 35 to 37) from the farm side, which
is also the walk from the farm (decision 11). The elf's house (x 78 to 84, y 23 to
27) and the tide pool footbridge (x 86 to 89, y 44 to 47) are untouched.

**Props (block):** a lantern stall x 72 to 74, y 44, with a basket of lanterns on each side; a
driftwood bench at (76,46) and (77,46); a bonfire at (67,46); posts with strings of lanterns
behind the stall (y 42); three lantern poles, and three more on the way in from the footbridge
(68,35), (75,35), (71,40). Lanterns float on the sea, and the pier's
own lamps burn. The fisher's boat, nets and pots are cleared off the shore for the evening
(note 147 M4).

**Player starts (8):** (68,38) to (75,38), a row below the footbridge landing, which
stays clear.

**Lantern floating:** buy a paper lantern at the stall, then stand on the launch
line (the shore, x 67 to 79, y 51 and 52, every tile that faces the sea, kept clear) and set it afloat. All
lanterns drift out together as the festival closes at 22:00. Once a year the
launch gives a small friendship gain with every attendee and a keepsake lantern for
the farm the first time. The price, the gain and the keepsake are open. Row y 50
stays open for walking along the shore.

**Villager tiles (draft for the owner to check; every tile is free ground):** 24
people, the 22 town residents with Aldreth plus Thalwen and Rushie (decision 5).
Dilly, Korvi, Marl, Maren, Rosmarin and Rundahl do not come.

People stand in small groups that look at something (`looks` in `festival-spots.json`).

| Group | Person | Tile |
| --- | --- | --- |
| Lantern stall, behind it, and a customer | Cordelia, Barnaby, Tilda | (72,43), (73,43), (74,46) |
| Host | Cuthbert | (77,48) |
| Round the bonfire | Alder, Aldreth, Bramwell, Rufus | (68,44), (69,45), (70,46), (68,48) |
| Behind the bench, and a friend | Hester, Walter, Dunmar | (76,45), (77,45), (79,46) |
| On the shore, looking out | Aurelle; Hattie, Podge; Linnet, Thistle; Odette, Dorrie | (68,50); (70,50), (71,50); (73,49), (74,50); (77,50), (78,50) |
| On the pier, children over the rail | Rushie; Fitch, Wren, Toby, Pim | (81,49); (80,50), (82,50), (80,52), (82,52) |
| Apart, by the tide pools' bridge | Thalwen | (84,48) |

**Light:** the clock stands still from the moment the player is in (note 111, the owner's rule, unchanged), so whoever came at 17:30
would stay in daylight. The Beach's map is therefore drawn as at 20:30, late dusk, with its lamps and floating lanterns lit, from the
moment the player has joined, or darker if the clock is later. Only the picture: the clock on screen, the stall's hours and every other
rule read the clock itself (`drawnMinutes` in `src/core/festivalclock.ts`). Claude's decision (2026-12-25), not yet seen by the owner.

**Aurelle's song** (`song-candle`, note 144) starts once that evening after the player's own lantern launch, when the lantern has
drifted off, each year and at any hour. If it has never been heard, it also starts by itself from 21:00. It plays on the festival's own
stage, and everyone at the festival stays where they stand but for whoever is in the cast's way. Also Claude's decision.

Hester leaves at 20:30 (decision 6). Open: the lantern's price, art and keepsake,
the friendship numbers, the drifting animation, and whether the
lantern stall keepers should be the hat-makers (they are the Cake Day costume
stall's too).

## Frostday on the frozen Forest lake (drafted 2026-11-11, owner answered the setup)

Date: Winter 8. Opens 12:00, closes 18:00, ends 22:00. Owner answers: the contest
is **Stardew's: catch 5 fish at the ice holes, else a villager wins** (saved Festival
of Ice page: 5 fish to win, Willy wins otherwise, judged by the mayor), and the
prize is **the Frostfin and a hat the first time**. The Frostfin is a festival fish
that bites only at the holes and counts towards the 5. Per decision 12 the lake is
shut before 12:00.

Place: `forest.json`, the lake x 34 to 64, y 12 to 34, frozen: the ice is
walkable. The farmstead road (y 35 to 37) is the south shore and the east shore
path is x 65 to 67. Players arrive from the south.

**Props (new):** twelve ice holes on the ice at x 42, 46, 50, 54 by y 22, 26, 30
(one tile each, cast into from an adjacent ice tile, no stand-on); a festival
counter at (58,36) and (59,36) (blocks, the built hat and furniture counter);
two benches at (40,37) and (41,37) (block); four snowmen on the east shore at
(64,19), (65,22), (66,26), (66,30) (block; the first two moved off the reshaped path to the
jetty). The ice carving, braziers, lanterns and bunting are decoration; their feet block
(note 147 W1).

**Player starts (8):** (46,36) to (53,36), a row on the south shore.

**The contest:** the player fishes at any hole with the usual rod rules and the
Forest lake's fish plus the Frostfin. Talk to Cuthbert at (55,36) to be judged;
5 fish wins. Winning gives one Frostfin each year and a hat the first time. The
rival is Rushie, who stands at a hole and wins if the player has fewer than 5.
Only Forest lake fish cast into a hole tile count (not the river). The contest
ends the festival after the judging, as Stardew's does. Built 2026-11-12 (see Built
status). How many fish multiplayer needs, the Frostfin's price and bundle use, and
the hat are open. Decided 2026-11-13 (owner): the Frostfin sells for 300g and has no bundle slot; the first-win hat is our own named winter cap (replaces `snow-cap`).

**Villager tiles (draft for the owner to check; every tile is free ground):** 24
people, the 22 town residents with Aldreth, Rushie and Dilly (decision 5).

Small groups that look at something, as at the fair (note 147 W1). The four sides of every
hole stay free to cast from.

| Group | Person | Tile |
| --- | --- | --- |
| Host | Cuthbert | (55,36) |
| Festival counter | Cordelia, Barnaby | (58,35), (59,35) |
| At the prize table | Podge, Hattie | (63,35), (64,35) |
| At the fish scale | Alder | (58,32) |
| Behind the bench | Hester, Aldreth | (40,36), (41,36) |
| Round the west brazier | Bramwell, Rufus, Tilda | (46,38), (45,39), (47,39) |
| At the east brazier | Odette, Dorrie | (60,39), (62,39) |
| Either side of the ice carving | Aurelle, Dunmar | (47,28), (50,28) |
| At the sledge on the ice | Linnet, Thistle | (59,25), (62,25) |
| By a snowman | Wren, Pim | (65,26), (67,26) |
| Beside the holes, and watching | Dilly with Fitch, Walter, Rushie with Toby | (41,23), (40,23), (53,23), (55,27), (54,28) |

Hester leaves at 20:30 (decision 6). Open: the Frostfin (price, art, bundle use) and the hat. A cast at a hole always lands in it, however long the charge (Claude's decision under note 147's
goal, 2026-12-25: a hole is the next tile, so only a tap of a tenth of a second hit it before).

## Hollow Eve in the hedge maze (drafted 2026-11-11, owner answered the setup)

Date: Fall 21. Opens 20:00, closes 23:30, ends 24:00 (`festivals.json`). Owner
answers: **everyone is in the maze, as in Stardew** (saved Spirit's Eve page: most
townspeople are in the haunted maze, frightened or confused; Pierre's booth stands
at the entrance; which tile each person stands on is not on the page, SC-137), and
**the children are kept out in odd years and go in with a talker in even years**
(saved page: Vincent is kept out in year 1 and goes in with Sam in year 2).

Place: `hedge.json`, 23 by 17 tiles, the odd-year maze at map x 4 to 22, y 1 to 15
(maze tile (mx,my) is map tile (mx+4,my+1)). The plaza is the strip x 1 to 3, y 1
to 15, joined to the maze by the opening at (4,2). The booth is at (3,4), the start
at (5,2), the chest at (21,14), the cart at (20,13) and the leave marker at (2,14),
all as built. No new areas are needed.

**The blocking problem.** The maze is one tile wide and has only 2 cycles, so a
villager standing in a corridor can wall off the way on. The tablet rule (no one
stuck) forbids it. Of its 127 tiles only 61 can be blocked without cutting off the
rest, and only 5 are dead ends. The owner chose everyone in the maze, so the draft
cuts **niches** into the outer hedge: one tile, opening onto a corridor tile that
is already on the outer ring. A niche is a dead end of length one, so it never
blocks and never joins two corridors. The long way round to the chest (45 tiles)
runs along the top row and the right column, so most niches are met in order on the
way. No two niches touch. The map grows by one hedge column on the east (23 to 24
tiles wide) so the east niches have a back wall. Owner accepted the niches on
2026-11-11.

**Props (note 147 M7):** the plaza bonfire at (2,8) and a hay seat at (1,7) (both block); the booth; lit gourds at (1,1),
(1,5) and (3,14) and a corn stook at (1,14) (all block); lanterns on the hedges' fronts, clipped balls on their tops.
Hedge niches are cut at the 15 tiles below.

**Player starts (8):** (1,11), (2,11), (3,11), (1,12), (2,12), (3,12), (1,13), (3,13),
a block on the plaza below the bonfire. The path to the opening at (4,2) stays
clear (x 2 and the rows above y 9), and the leave marker (2,14) stays free.

**Villager tiles, odd years (draft for the owner to check):** the 22 town residents
with Aldreth. No area resident attends (Rosmarin and Rundahl never come, the rest
are at their own festivals).

| Zone | Person | Tile |
| --- | --- | --- |
| Gate, beside the maze mouth | Cuthbert | (3,1), clear of the booth's awning |
| Booth keeper | Odette | (2,4) |
| Bench by the fire | Hester | (1,7) |
| Children, round the fire | Fitch, Wren, Toby, Pim | (1,8), (3,8), (1,9), (2,9) |
| Top niches, inn family first | Hattie, Podge, Linnet, Thistle | (6,1), (10,1), (12,1), (16,1) |
| Top niches, store | Dorrie, Alder | (18,1), (20,1) |
| East niches | Tilda, Rufus, Cordelia, Barnaby | (22,3), (22,5), (22,9), (22,11) |
| Bottom niches | Bramwell, Walter, Aurelle | (20,15), (16,15), (8,15) |
| Dead ends | Dunmar, Aldreth | (11,14), (15,12) |

That is 7 on the plaza and 15 in the maze. The built sights stay: the three scares
at (11,4), (13,8) and (15,10), and the talker at (17,12). The villager in a niche
speaks one line when talked to from the corridor tile it faces. Hester leaves at
20:30 (decision 6), which is half an hour after opening, so the bench is empty for
most of the night.

**Even years.** The larger even-year maze is still not designed, so its niches and
the reward are open. The rule is the same: a niche per villager, never a corridor
tile. In even years one child goes in with a talker, as Stardew's Vincent with Sam
(proposal: Toby with Walter); the other three stay at the fire.

**Built status (2026-11-14).** The even-year maze is `src/content/maze-even.json`: 27 by 21, generated (seed
fixed, a few loops added), 4 scares and a talker on dead ends, a hidden gap that saves 32 steps, with the same S
and E markers (`MAZE_EVEN`, `mazeForYear(year)` in `maze.ts`). The even-year reward (default, the note was
silent): the hat the first time, else a bigger sack, 4 hazelnuts, 4 cranberries and a pumpkin (about 980g,
against about 530g in odd years). The villagers' niche lines are placeholders, one per person, in
`src/content/hollow-eve-lines.json`. The even-year Tiled map is `src/content/maps/hedge-even.json` (32 by 23, the
plaza strip at x 1 to 3 as in the odd map with a second lantern group, the maze at map x 4 to 30, y 1 to 21, an
east back wall column), chosen by year: the festival has `evenYear` (map `hedge-even`), `festivalMapFor(f, year)`,
`festivalPlace(f, hall, year)`, and the layout key `hollow-eve@even` in `festival-spots.json` (`festivalLayout(f,
hall, year)`, `FestivalOpts.year`). It has 14 niches (a placeholder draft: the 13 of the odd year plus Toby, who
goes in as the note proposed; Walter and Toby are in neighbouring bottom niches, 5 tiles apart), Dunmar and
Aldreth on two dead ends, and Fitch, Wren and Pim at the fire. Starts, booth, gate and leave marker are as in the
odd map. Tests: `tests/festivalmaps.test.ts` ("the even-year hedge map"), `tests/festivalroutes.test.ts`.
The niche and dead end tiles are a draft for the owner to check in play.

Open: the villager lines (final text, with the voice sheets), the
booth's stock beyond the built three items, the even-year maze and its niches, the
reward chest items, whether Hester should be placed at all after 20:30, and whether
the gate needs Cuthbert (he only greets).

## Hat Parade on the Hearthwell street (drafted 2026-11-11, owner answered the setup)

Date: Spring 10. Opens 12:00, closes 18:00, ends 22:00 (`festivals.json`, the day
hours). Owner answers: the player **marches in the line** (a slow march, a hat worn,
nothing to win or fail); **all the villagers march from 14:00 to 15:00 and stand by
the square otherwise**. **The march is auto-play, like Stardew's Flower Dance
(owner, 2026-11-11):** a scripted scene that moves every marcher and the player along
fixed waypoints, so nothing can block or jam. Unlike the dance, the festival does
not end after it (saved Flower Dance page, SC-127).

Place: the Hearthwell map's festival variant. The square x 64 to 80, y 54 to 70
holds the crowd, and the middle street y 60 to 64 carries the march west to the
turn and back. The `hat-parade` entry in `festivals.json` already has the zone
x 14 to 80, y 54 to 70.

**The march.** Out and back, along the same street, because the owner wants the
crowd at the square before and after. At 14:00 the line forms at the square's west
mouth (64,61) and walks west along the **out lane y 61**, over the main bridge, to the
turn at (48,61), crosses to the **back lane y 60** and walks east to
(64,60) by 15:00. These are the two rows of the bridge's deck, the only ones over the river
(the back lane was y 63 until 2026-12-25, over the water). To and from the lanes everyone takes the
shortest way round what stands on the square that day, and round each other's spots
(`paradeSteps`). At 14:00 a player at the square joins the line
and the script walks them with the rest, with input off, so there is no pass-through
or wait rule and no jam on a tablet or between players. A player elsewhere when it
starts just sees the march go by. The line, from the head: Cuthbert, the four
children, then the other 17 in the same order as the table below. Placeholder
numbers: 33 tiles of walking a person, 22 people a minute apart, to tune in play.

**The player's part.** Wear any hat (the Parade Ribbon is free the first time,
built). Be at the square's west mouth at 14:00; the script walks the player out to
the turn at (48,61) and back, then returns control at the square, and Cuthbert at
(66,65) says his closing line. Once a year this gives **+20 friendship with each
villager who marched** (owner, 2026-11-11, a placeholder to tune in play; no hat-count
scaling). A player who skips it loses nothing, and the
counter works either way (the three hats at 300, 500 and 400g, as built).

**Props (new):** the hat counter at x 74 to 75, y 56 (2 tiles, blocks, the built
parade counter); a well at (72,57) (blocks); two benches at (77,58) and (78,58)
(block). Bunting along both sides of the street, a banner at the turn and ribbons on
the lamp posts are decoration only. The cart stop (66,58) stays.

**Player starts (8):** (2,62) to (5,62) and (2,63) to (5,63), a block just inside
the farm exit. The `from_farm` entry (3,61) stays clear. The player walks the 60
tiles from here to the square (decision 11), so the farm invitation says to leave
early.

**Hats (2026-12-25):** all 22 wear a hat from `hats.json` all day (`paradeHats` in
`festival-spots.json`), drawn as the player's hat is, so in one shape and its own colour.

**Standing tiles, 12:00 to 14:00 and 15:00 to 18:00 (draft for the owner to
check; every tile is free ground off the street):** the 22 town residents with
Aldreth. No area resident attends.

People stand in small groups that look at something (`looks` in `festival-spots.json`, note 147 A6c).

| Group | Person | Tile |
| --- | --- | --- |
| Behind the hat counter | Cordelia, Barnaby | (74,64), (75,64) |
| At the mirror | Odette, Dorrie | (76,67), (75,68) |
| At the west hat stand | Linnet, Thistle | (71,66), (70,65) |
| At the east hat stand | Tilda, Rufus | (78,70), (80,70) |
| Round the ribbon pole | Aurelle, Aldreth, Dunmar, Fitch, Wren, Pim, Toby | (70,72), (69,71), (78,73), (73,75), (75,75), (71,74), (77,74) |
| Over the well | Hattie, Podge | (66,68), (68,68) |
| Bench | Hester, Walter | (77,66), (78,66) |
| West side | Alder, Bramwell | (67,65), (66,65) |
| By the fence | Cuthbert | (66,74) |

The 17 marchers after the children are, in order: Hattie, Podge, Linnet, Thistle,
Odette, Dorrie, Alder, Tilda, Rufus, Bramwell, Aurelle, Dunmar, Cordelia, Barnaby,
Walter, Aldreth, Hester. Hester goes home at 20:30 (decision 6), long after the
march. The route data is a waypoint list per person (the note 79 data shape): stand
tile, then the out lane tiles, the turn, the back lane tiles, the stand tile.

Open: the exact march speed, whether a late player joins at the head or misses it,
the lines, and whether the turn marker needs a sign. The well and bench tiles (72,57),
(77,58) and (78,58) need checking against the Hearthwell square when it is drawn.

## Built status (2026-11-12, #876)

Built, with tests (`tests/festivalroutes.test.ts`): the route layer and the layouts for
all festivals but the Night Market. All tiles, numbers and the layout tiles below are
placeholders to check in play.

- **Data:** `src/content/festival-spots.json` has, per festival (and `midwinter-feast@hall`),
  the 8 start tiles, one standing tile per person, `keepClear` tiles, and the extras: the
  Seedswap hunt (50 s, 9 to win, `lastStart` 17:30, the odd and even packet tiles), the 12
  Frostday holes, the Hollow Eve niches.
- **Core:** `src/core/festivalroutes.ts`: `festivalWhere` is the festival layer of the note 79
  route (nothing before opening or after the end, standing from opening to the end, Hester
  `home` at 20:30), `villagerNow` picks it before the normal route, `festivalHolds` names
  the map condition of today's layout. `RIVALS` (Seedswap: Linnet; Frostday: Rushie) and
  `ENDS_AFTER_MAIN_EVENT` (Seedswap, Frostday) hold the 2026-11-12 decisions as data and
  helpers. The hunt, judging, ice fishing, lantern floating and cake table were built
  after this pass (see the activities below and note 66), and `finishHunt` ends the Seedswap
  and Frostday festivals after their event.
- **Hat Parade march:** a timed waypoint path per marcher (stand tile, mouth (64,61), out
  lane y 61, turn (48,61), back lane y 60, mouth (64,60), stand tile). Placeholder pace:
  1 game minute per tile while marching, 0.5 while walking to and from the line, 1 minute
  between marchers; the whole march runs from 14:00 to about 14:55. `paradeLaps(joinedAt)`:
  one lap, or a second lap when the player joins after 14:00, starting at the join minute
  or when the first lap ends, whichever is later. The player is slot 22, the tail. The
  scene now walks the player along it (`FarmScene.updateParade`, `playerMarchAt`); that the
  villagers' line matches is left for play.
- **Maps:** a festival layout is a set of conditional layers (`when` the hold, note 81 and 71)
  on the existing map, not a new map id: `festival-hat-parade`, `festival-cake-day` and
  `festival-midwinter-feast` on Hearthwell, `festival-seedswap-fair` and `festival-frostday`
  on the Forest, `festival-lamplight-evening` on the Beach (delta), and
  `festival-midwinter-feast-hall` on the hall. Each adds blocking props, services (hat
  counter, seed stall, costume stall, lantern stall, cake table, festival counter), the
  8 `<id>_start_N` entries, and moves any tree, forage, rock or weed on a festival tile
  into a `quiet-` layer shown `unless` the hold (the whole clearing for the Seedswap). The
  Frostday ice is a `ground-` layer that makes the lake walkable, the lake's block moving
  to a `collision-lake-` layer shown `unless` the hold; the holes stay water and blocked,
  and are `ice-hole-N` regions. The green gets the Showing props and starts directly, and
  the hedge map grows to 24 wide, with 13 niches cut and the starts added
  (`festivals.json` zone width 24). `FarmScene` adds today's hold to the map holds.
  `FarmScene` still sends the player by the farm sign for the green and hedge; the plain
  walk (decision 11) is not wired.
- **Changes to the drafts above:** the Hollow Eve note names 15 niche tiles but lists 13
  (6 top, 4 east, 3 bottom), so 13 are cut, the other two people stand at dead ends.
  Aldreth moved from (15,12), a pocket cut off behind the scare at (15,10), to the dead
  end (17,13). Hester sits on the bench tile (1,7) (a `seated` entry in the data). The
  Beach and Forest festival maps hide decorations only on the tiles they use; the sim
  test seed moved from 2 to 3 because moving objects reorders forage spots.
- **Activities built as rules (2026-11-12, tests `tests/festivalactivities.test.ts`):**
  `src/core/seedhunt.ts` (packet set by year parity, start window from opening to
  `lastStart` 17:30, 50 s clock, pick up by tile, 9 wins, timeout loses and the rival
  Linnet wins, `finishHunt` ends the festival at its end time through `leaveFestival`
  for festivals in `ENDS_AFTER_MAIN_EVENT`). `src/core/cakeday.ts` and
  `src/content/cake-day.json` (hand in one cooked dish, once a year, every attendee gains
  points by the dish quality; the points 20, 30, 40 are placeholders, the numbers are
  still open). `Friendship.award` is the new way to give points outside gifting.
- **Scene hooks built, unplayed (2026-11-12):** `FarmScene` starts the hunt when the player
  talks to Cuthbert on the Forest (`huntOffer`), draws the packets as yellow squares, shows
  a countdown text, picks up by walking onto a tile, then shows the win or lose line and
  calls `finishHunt`. The `cake-table` service hands in the held cooked dish
  (`handInCake`); `CakeScene` (2026-11-13) lists the dishes in the pack (`cakeDishes`) and hands in the chosen one. No new data was needed.
- **Lantern floating built as rules (2026-11-12, tests `tests/lanterns.test.ts`):** `src/core/lanterns.ts`
  and `src/content/lantern-float.json`. Buy one paper lantern at the stall (open hours, one per
  year, money), set it afloat once a year from the launch line; every attendee gains points via
  `Friendship.award`, and the first launch ever also gives the keepsake lantern (tracked in
  `festivalsJoined` as `lantern-launch:<year>` and `lantern-keepsake`). Both items are defined in
  `items.ts` from the JSON (`keep`, Keepsakes category). Placeholders, open in the note: price 100,
  gain 20 points, the names and art of the lantern and keepsake. Scene hooks, unplayed: the
  `lantern-stall` counter buys (`FarmScene.lanternStall`), and acting while standing on or facing
  the `launch-line` region launches (`launchLantern`). No drifting animation, no dusk tint. The keepsake
  is now a placeable farm decoration (see the next entry).
- **Owner decisions built (2026-11-12):** Cake Day points are 60 / 90 / 120 per attendee (Luau scale, from the saved wiki page). The Seedswap hunt prize: the first win ever gives the Straw Boater (`g.wardrobe.add`, tracked as `seedhunt-hat` in `festivalsJoined`), every year's win gives a `rare-seed-packet` (`seedhunt-win:<year>`, `awardHuntPrize` in `seedhunt.ts`, called from the `FarmScene` hunt end before `finishHunt`; data in `src/content/hunt-prize.json`). The packet is a plain item for now (sell price 200 placeholder, the crop it grows is open). The keepsake lantern is now a `decor` placeable (`placeables.json`, no keeper price, farm only, lifted by hand) instead of a carried keepsake; the keeper's list uses `farmDecorForSale`. Its art is a placeholder block.
- **Not built (open or blocked):** the rare packet's crop and sell price; multiplayer packet counts; the even-year maze and its niches; Hollow Eve niche
  lines; who walks the villagers between standing tiles (scene); Frostday
  activities; the cake table scene, the lantern drifting animation and costume stall behaviour; the shut zone
  for the Frostday south shore (the zone stays the lake, since the shore is the Forest road).

- **Frostday ice fishing (2026-11-12, tests `tests/icefishing.test.ts`):** `src/core/icefishing.ts`
  with data `src/content/ice-fishing.json`: 5 fish win, the twelve holes from the layout,
  only Forest lake fish cast into a hole count, the lake is shut before 12:00. The Frostfin
  (`FROSTFIN`, kept out of `fish.json`) replaces a fish bite at a hole with a 20% chance
  (placeholder), never on the tutorial cast, and counts. Cuthbert judges: 5 wins any time,
  a short count loses from 17:00 (placeholder) and Rushie wins. A win gives one Frostfin a
  year and the hat the first time (`awardIcePrize`, same route as the hunt, placeholder hat
  `snow-cap`); `finishIceFishing` ends the festival through `leaveFestival`. Scene hooks:
  `FishingData.ice` is the only fishing change (bite swap and count); `FarmScene.iceFor` and
  `iceTalk`. Open: Frostfin price (300 placeholder), art and bundle use, the hat, the judging
  time, multiplayer count. Leftovers: no on-screen counter while fishing, the Frostfin is not
  in the fish log's saved kinds (`FishLog.load` drops unknown ids, so it only counts toward
  the total until a fish.json entry is chosen), and a hole cast needs the player to face the
  hole with ice between (the first water tile is the hole), not checked in play.

**Built 2026-11-13 (#876):** the ice fishing count shows on the status line while the contest runs
(`iceCounter`); the cake table opens `CakeScene`, a dish picker; the lantern launch drifts a glowing
dot north and fades it (`driftLantern`, placeholder look).

## Built status (2026-11-13, scene walking)

`villagersOn` (`townfolk.ts`) now takes the festival layer first (`villagerNow`), so on a festival day
everyone in the layout stands at their spot from opening on every map the festival uses, Hester goes home
at 20:30, and the Hat Parade marchers walk the line (`Present.marching`). `FarmScene.syncVillagers` runs the
minute on between the 10 minute clock ticks on festival days, so the march moves a tile a minute, and a
marcher glides between tiles (a 600 ms tween, placeholder). Defaults where the note was silent: villagers pop
in at their spot when the festival opens (no walk from their normal place; only the walk to and from the
march line); the green and the hedge show the layout villagers too (time is frozen there, so they stand);
in the hedge, talking to a villager shows `nicheLine(id)` with their name instead of the normal talk (no
gift or friendship step there). The walk-in at opening is dropped (decision 13, 2026-11-29). The player joining the march and the even-year map are built (below and above). Tests in
`tests/townfolk.test.ts`. Not looked at in a browser.

## Built status (2026-11-14, the player joins the march, #876)

`src/core/parade.ts` and `FarmScene.updateParade`. A player standing on the square or its green (x 64 to 80, y 60 to 75) with a
hat worn, from 14:00 to 14:30, falls in at the tail with no prompt (the note said "joins the line"; a player who
does not want it stays off the square or goes hatless). Input is off from that moment (use, action, taps, doors
and walking), the farmer waits on the tile they stood on until the line reaches them, marches out to the turn and
back as slot 22, and walks back to the tile. A late join (after 14:00) sets `paradeJoinedAt`, so the villagers do
the extra lap (`paradeLaps`). The join is kept in `festivalsJoined` as `hat-parade-march:YEAR:MINUTE:X:Y`, once a
year. At the end `finishParade` gives +20 friendship with each of the 22 marchers (`PARADE_FRIENDSHIP`, once a
year) and shows Cuthbert's closing line as a message (placeholder text, he does not walk to (66,65)). The lock
lasts from the join to the end of the march: about 45 game minutes for the 14:00 join, up to about 80 for a
14:30 join, 30 to 60 seconds of play. A hat is any hat. Tests: `tests/parade.test.ts`. Not looked at in a browser.

Settled 2026-11-20: the reveal shows the giver walking over and a present float (placeholder). After a successful gift the giver walks from their seat to the nearest free tile next to the recipient, pauses 1.5 s and walks back, while the present icon floats up over the recipient; the message and rewards are unchanged. Scene code: `src/scenes/farm-feast-reveal.ts`; pure plan: `src/core/feastreveal.ts`.

**Built 2026-11-29 (decision 12):** `festivalMapShut` in `festivals.ts`; `festivalStepShut` now shuts the whole festival map to anyone coming in from another map before opening (the Forest and the delta included), and keeps the zone rule for steps within the map. `FarmScene.exitShutForFestival` already calls it, so the shut line shows and the player stays put. Tests in `tests/festivals.test.ts`.

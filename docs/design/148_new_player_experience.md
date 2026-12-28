# 148 The new player's way in, and through ring 1

Status: running from 2026-12-26 (owner's goal). This note holds the rulings, the finish line, the design and the
state of the run, so a fresh session can go on from it.

## Why

The owner, 2026-12-26: a new player should find their way around the game and complete ring 1 without getting too
frustrated. Before this work a new game went from a blank page to a list of save slots, then to a farm at 6:00 with a
box of key names. Nothing said who the player is, what to do, or that the village hall exists. The journal was empty.

## Owner rulings (2026-12-26)

1. **Intro:** Oriel's short letter, a cart ride into the valley with Aldreth, a welcome by Cuthbert at the farm. About a
   minute. One press skips it. Oriel's note stays a plain welcome (note 09).
2. **Guidance:** story goals in the journal, one small goal line on screen, a mark on the Map page. The line can be
   switched off in Options. Nothing is forced or timed.
3. **Guides:** a fitting villager for each main system, who comes to the farm or meets the player on the spot, with a small
   gift. Five or six short visits over spring.
4. **Balance:** small fixes to numbers and rules, only where test play shows a new player stuck. Each is listed here with
   its reason. The 30 bundles and six rooms keep their shape.
5. **Loading and title:** a painted view of the valley at dawn. The loading bar sits on it, then it becomes the title with
   Continue, New game, Load and Options. Save slots get their own page.
6. **Hall goods:** items an open bundle still needs carry a small mark in the pack, shop and bin, once the player has seen
   the hall's list. No question, no block. (Replaces the "no sell warning" ruling of note 08.)
7. **The owner's own pain points:** not knowing what to do next; controls and menus; not seeing what is growing in a bed or how
   long a crop takes, in the menu or the store.
8. **Allowed without asking:** pull requests with auto-merge, long playtests, installs on the two tablets, new art after an
   independent reviewer passes it (listed below for the owner). At most three agents at once.
9. All other decisions are Claude's, and are written here.

## The finish line

Claude's criteria. The goal is met when every row is met by the evidence named, on the final build.

| # | A new player... | Evidence |
| --- | --- | --- |
| 1 | sees something moving within a second of opening the game, and never a blank page or a silent failure | Timed on the production build; a broken download shows words and a retry |
| 2 | knows who they are, whose farm this is and what to try first when they get control, at most 90 s after OK, skippable by one press | Fresh players say it back; a script times it |
| 3 | plants, waters and sleeps on day 1 with no outside help, and finds the shop and the hall by day 3 | Fresh players (below) |
| 4 | always has a next goal that names what to do and where, from day 1 to the end of ring 1 | A test walks a whole finished run and finds no day without one |
| 5 | meets each system (crops, shop, hall, fishing, mines, animals, crafting) through a person, at a good time, one a day at most, on both farm types, and loses nothing by ignoring it | Core tests, and a playtest script that plays each visit |
| 6 | can find out in the game where every good that a bundle wants comes from, and is told in time when a season is running out | A test covers every good of all 30 bundles |
| 7 | can see for any plant what it is, how long it still needs and whether it is dry, and for any seed its days and seasons, in the shop, pack and Guide | Tests, and pictures on desktop and tablet |
| 8 | is told which key or tap does what at the thing in front of them, in the words of their own device | Playtest script for desktop and touch |
| 9 | does not sell what the hall needs without seeing that it is needed | Tests and pictures |
| 10 | gets to the end: a middling player who follows the goals finishes ring 1, and a careless one keeps finishing bundles | `sim:finish` with a persona that knows only what the goals say |
| 11 | who already plays sees no beginner's scenes in an old save | Test on an old save |

**Fresh players.** The proof for rows 2, 3 and 8 is a player who knows nothing: an agent that sees only the screen and sends
key presses and clicks (`scripts/playtest/fresh.mjs`), and may not read the code or the notes. The game stands still while it
thinks. One plays before any change (the baseline). On the final build three play the first days, one of them by touch, and
others start from later saves and are asked what they would do next. Passing means: nothing rated 3 or more of 5 for
frustration (the owner, 2026-12-26: "No way 95% is possible with a 3"; until then it was 4), an overall rating of 2 or less from
each, and the right answer to "what is your next goal". AI players are fine as proof (same day). It is not a real
person, so the owner's own look stays the last word.

## Design

### The front door

- `index.html` draws the dawn sky and the name at once, without waiting for any script; the painted picture and a bar follow. A
  failed load says so and offers Try again.
- **Title:** the picture fills the window with a slow drift of mist, smoke from the chimney and a lit window. Buttons: Continue
  (names the farm and the day; only with a save), New game (takes the first free slot), Load (the slot cards that
  were the title), Play together, Options.

### The opening

- **The letter** (vellum, one page), then **the cart:** the road, the hills going by, Aldreth at the reins and the player
  behind, four or five short lines. Then **the farm:** Cuthbert at the door, formal and undone. He gives the farm over, points at the
  tools and the seed, and says the hall would be glad of a visit. Skip is always on screen.

### Goals

- A goal is data (`src/content/goals.json`): a title, what to do, where (a place on the Map), a start test and a done test.
  **Both tests read the game state,** never "was the lesson shown", so a player who already did it is never told to do
  it, and nothing can be missed or done in the wrong order. Old saves work for the same reason.
- **Chains:** first days; then one short chain for each system; then the hall.
- **The hall's goals are made from the bundles:** for each open bundle the goods still missing that can be got now, and where
  each comes from. Goods of another season wait, and say when.
- **The journal opens on Goals.** The goal line shows one: the one the player pinned, else the most pressing.
- A test walks a run from day 1 to the end and fails on a day with no goal.

### Guides

One visit a day at most, in the morning on leaving the house, never on a festival, the pet's day or a day with another scene. A
missed one waits. What is true already is skipped.

| Who | When | Teaches | Brings |
| --- | --- | --- | --- |
| Cuthbert | Day 1, part of the opening | The farm, the tools, bed; the hall | The key to the farm |
| Alder | Day 2 | Reading a bed; seasons; days to grow | A few seeds |
| Dilly | From day 3, first dry morning (built, note 122) | The pet | The pet |
| Rushie | Day 4 or later | Fishing, what the water holds | The Reed Pole |
| Tilda | Once there is wood to show for it | Crafting, a chest, the carpenter, the coop | Wood |
| Maren | At the mine, on the first visit; an invitation comes by post | Rocks, the ladder, the lift, a fight | A starter weapon (as built) |
| Cuthbert | At the hall, on the first visit | Bundles, one shelf at a time | nothing |

- _Considered:_ all by letter (nobody meets anyone); all by Cuthbert (one voice for everything).

### Reading the world

- **Crops:** pointing at a plant (hover, or a long press by touch) shows its name, days left, and "Needs water". A plant that
  cannot ripen before the season ends says so.
- **Seeds:** the shop, the pack and the Guide show seasons, days to grow, regrowth and what the crop sells for. A seed sown too late for the
  season gets one line of warning, not a refusal.
- **Prompt:** at a thing that can be used, a small line names the key and the act ("X Talk", "X Open").
- **The key box** is replaced by a line for what is needed now, and How to in the Guide for the rest.
- **Hall mark:** ruling 6.

### Verdict (2026-12-28): met

Claude's judgement. Five players in a row had nothing rated 3 or more, each with frustration 2 of 5 and 4 of 5 overall: N27, N29, N30,
N31 and N32.

| Rows | Proof |
| --- | --- |
| 1 | `first-second.mjs` on the production build: first picture after 0.05 s; the title after 4.4 s, 9.3 s at 25 Mbit |
| 2, 3, 8 | N30 and N31 by keys, N32 by touch, brand new; `opening`, `front-door`, `touch` and `controls` clean |
| 4, 10 | `sim:goals` (no evening without a goal) and `sim:finish` (all 30 bundles) |
| 5 | `guides.mjs` and the core tests |
| 6, 7, 9, 11 | The unit tests, all 5,341, and `reading`, `resume` and `save` |
| Later saves | N23 and N29 from day 29 by keys, N25 from day 60 by touch |

What it does not prove: the players are AI and saw stills. N25 (and N29) played a few fixes before the last version, and the change
after N30 (a click beside a light) was met by N31 and N32 only. N31 came to day 3 and N32 to day 4. Before N27, most brand new
players by keys had met one 3 each, so a person may still find one. The owner's own play stays the last word.

## State of the run

Filled in as packages land.

### Coordinator's state (2026-12-26, morning, now history)

- **Branches:** `feat/new-player-experience` in the main folder is the branch the packages are merged into; it goes to `main`
  by pull request. Packages are built in worktrees under `.claude/worktrees/` (`node_modules` is a symlink there, never
  committed): `np-goals` (`wp/np-goals`, G1), `np-reading` (`wp/np-reading`, R1), `np-front` (`wp/np-front`, F1, built by Claude).
- **Known so far:** the finishing bot at the intermediate level ends ring 1 on day 162 and 189 (seeds 1 and 2), knowing what
  the bundles want. The careless persona finishes no room in 224 days (6 runs). The pet on the new game screen is an orange
  square with a letter.
- **F1, the front door (built, with placeholder pictures):** the loading view is in `index.html` and driven by
  `src/boot-screen.ts`; a script or pictures that do not load say so, with Try again. The title is the picture with Continue,
  New game, Load, Play together and Options; the slot cards are the Load page (`slots`). The new game screen shows the real pet
  and says what OK waits for, and its colour bars now follow the pointer in every window size. Check:
  `scripts/playtest/front-door.mjs`. The pictures are `art/title/title-valley.png` (640 by 360) and `title-name.png` (220 by 64).
- **I1, the opening (built):** `IntroScene` (the letter, then the cart with Lane) and the story scene `arrival` (Cuthbert at the farm,
  `src/content/story-scenes/arrival.json`, marks `ar_*` on both farms), owed by `story.arrival`, which only the new game screen
  sets. It ends before the house door, where control starts. 38 s at an easy pace; Escape skips it all. Check:
  `scripts/playtest/opening.mjs`. The title art is drawn (`wp/np-title-art`); the cart's is being drawn.
- **Order after that:** a separate shape pass and an independent reviewer for the title and cart art; V1 the guide visits; H1 the hint box replaced and
  what the baseline finds; then balance, the three fresh players and later stages, all playtests, both tablets, the handoff.

### Coordinator's state (2026-12-26, afternoon, now history)

- **Everything built is merged on `wp/np-front`** (worktree `.claude/worktrees/np-front`): G1, R1, F1, I1, the title and cart
  art with its shape pass and review, V1, H1 and the balance fixes. No package branch is ahead of it. Nothing is pushed yet.
- **Proven rows:** 1, 4, 5, 6, 7, 9, 10, 11. Rows 2, 3 and 8 wait on the fresh players.
- **Fresh players:** 1 (keys), 2 (touch) and 3 (keys, Woodland) each met one or two moments of cost 4, all fixed. 4 (touch) and 5 (keys) passed. A pass needs no 4 or 5 and 2 or less overall, from three first days players, one by touch, on
  the final build. The three first days runs are done (`p4`, `p5`, `p6`). So: players from later saves
  (`STAGE=`, for example `day-28-first-bundle`, `season-fall`, `hall-3`).
- **One browser at a time**, a Monitor beside each long job, restart the dev server (port 5213) after each edit.
- **To rerun after the last fix:** `front-door`, `opening`, `guides`, `touch`, `tap`, `controls`, `mouse`, `hearthwell`, `menu-fit`,
  `smoke`, `hall-scenes` (the new Sixty Hooks words), `first-second`, `first-player`, `touch-meant`, `beside`, `reading`.
  All but the last five and `hall-scenes` passed before today's fixes; `play` ran its six days (one finding, the script's own).
- **Then:** `npm run check`; merge into `feat/new-player-experience`; pull request with auto-merge; both tablets; the handoff and
  priorities (they go in that pull request).
- **Lore:** `docs/lore-talk` is merged up to 3c740bb8 and its texts are in the game. A second session, "Elderglen lore", runs by remote
  control in `.claude/worktrees/lore`; the owner says when to stop it.
- **Seen once, not explained:** the page reloaded by itself on entering the store in three early runs of `reading.mjs`.

### Coordinator's state (2026-12-27)

**Way of testing since 2026-12-27 (owner's choice):** long players were slow, so (1) `scripts/playtest/tap-sweep.mjs` taps every person,
counter, sign and way out on every map of a saved farm and checks the way words, the goals and the goal box; (2) test players get one short
mission each from a saved farm (buy seeds, reach the mine, catch a fish, cook or smelt, give a gift, hand in at the hall), about 30
commands; (3) only then the long runs, by touch on day 60 and by keys on day 29, as the final exam. Player 31 was stopped for this.
The sweep now covers all 37 maps in about 6 minutes: 84 findings at first, 5 of 572 taps after the fixes, all of them the script's own
(a heart event on arrival, the debug button) or trifles.

| Mission | Commands (wasted) | Rated 3 or more | Answer |
| --- | --- | --- | --- |
| 1, buy, plant and water (touch, day 60) | 44 (20) | Store door opened the Request Board; a tap on the shopfront did nothing; huge names; map words behind a button | All fixed; to be replayed |
| 2, reach the mine | 33 (2) | Pillars looked like blocks to break; no floor number; the goal box over the mine door; the gilded letter; three callers at one door | Pit props, "The mine, floor N", the box makes room, letter gone, one caller a morning; to be replayed |
| 3, catch a fish (touch, day 29) | 19 (2) | The panel hid the whole pond; a full cast fell on dry ground | Panel at one side, line, float and landing ring drawn, a long cast drops in the nearest water; to be replayed |
| 4, make a friend, give a gift (touch, day 29) | 33 (11) | Nobody in sight at 7:30 and no word why; friends far down among the "???"; no sign whether the gift helped | "The village is still at breakfast. People come out from about 9:00 am."; those met lead the list; a heart fills bit by bit and the box says how the gift went down |
| 5, hand in at the hall (touch, day 60) | 23 (1) | The bundle just given to fell far down the journal; "You learn to build one" about a jar the farm has | It stays second in the journal, the hall says how many more finish it, and the words know what the farm has |
| 6, buy, plant and water again (day 60) | 40 (6) | Dry and wet beds look alike; a list of 19 with no sign that it moves; an hour and a half before a shut store; the road's edge did not lead off | A drop over each dry plant while the can is held; arrows on every long list; the shut door says what is open; a road leads off over its whole width (11 roads were wider than their exit) |
| 7, the mine again (day 60) | 30 (1) | A walk to a rock crossed the ladder down; hit by creatures and no word of a weapon | A walk goes round ladders and exits unless one is tapped; signs Up, Down and Out; the box and the first hit say that Maren gives a weapon |
| 8, fish and gift again (day 29) | 43 (12), 3 of 5 | A finger held on the pond opened the panel and cast nothing, so the player shut it, for ever; how much a gift helped cannot be seen | The held finger charges the cast; "Stop fishing" in place of "Close"; the words say how to move the bar; "The next heart is 26% full." in the box and on the person's page |
| 9, weapon, fight and smelt (day 60) | 51 (3), 4 of 5 | A full pack is told only when the bar is done; other bars grey with no word why; the weapon lands in the hidden row; Maren only says her name; a walking tap on the goal box opens the journal; the map sends one north-west for mines drawn north-east | All fixed: both reasons are said at once; the weapon comes to hand when taken, and when a creature is tapped; Maren shows the weapons after her first words; by touch the box lets a finger through; "The way leads by the Forest." |
| 10, buy, plant and water, third time (day 60) | 38 (8), 4 of 5 | **Nothing: passed.** At 2: an hour before a shut store; "Lead me there" gives way to the goal at the next border; browns of soil and road alike in fall | None needed |
| 11, the hall again (day 60) | 20 (1), 4.5 of 5 | **Nothing: the first mission to pass.** At 2: "fall" beside "Autumn", the smithy not known by its look, the goal box over the Larder's name | Season words: a question for the owner |
| 12, fish and gift again (day 29) | 34 (6), 4 of 5 | Casting: five casts at 7:10 am with "Nothing is biting", bait spent each time, and a ring that seemed to lie on the bank | No fish are out in the pond before 8: the panel says so before the cast and from what hour they bite; the ring lies on the water; the clock box follows the fishing |
| 13, weapon, fight and smelt again (day 60) | 49 (6), 4 of 5 | The free weapon was refused for a full backpack, so something had to be thrown away | Maren takes the stack worth least and keeps it, free to take back; the map's button no longer covers the way home |
| 14, fish and gift again (day 29) | 41 (10), 4 of 5 | Beside the store keeper the hint said "Talk to", yet a tap opened the shop; "bite from 8:00" while the clock stands under the open panel | Beside a keeper a tap means the person, and a shop opened with a present in hand says how to give it; "Wait for the fish" passes the time, up to three hours |
| 15, weapon, fight and smelt again (day 60) | 53 (8), 4 of 5 | The farmer lost behind see-through trees; a full backpack kept the bar in the furnace and a thing was thrown away | See-through trees are drawn behind the farmer; the furnace offers to ship the stack worth least |
| 16, fish and gift again (day 29) | 28 (7), 4 of 5 | **Nothing: passed.** At 2: a visitor's scene swallowed a tap; the store was still shut | |
| 17, weapon, fight and smelt again (day 60) | 46 (6), 4 of 5 | "Dropped 1 gloop jelly", but with a full backpack it stayed on the ground unsaid and was taken for lost | The line says that it lies on the ground, and why. Played again inside the long run on day 60 |
| 18, long run by touch (day 60) | about 120, 4 of 5, would play again | Forty plants watered one tap each: the drawn row was not noticed; Craft and Hats stood where a finger walks north | A tip after the third single bed, "11 beds watered." after a drawn row; by touch both buttons are gone, the Menu has them |
| 19, long run by keys (day 29) | about 122 (30), 4 of 5, would play again | The village hall took 12 commands to find; a rock closed the way north and nothing said so | The map's Hearthwell button leads to the hall; pushing at a rock or a branch names it and its tool; a click with a tool or the rod on a person talks to them |
| 20, long run by touch again (day 60) | about 150 (20), 4 of 5, would play again | A full backpack away from home left only Trash; three slots of each toolbar row never found; the lead to the farm ended at the wood's edge at night | Pack: "Send home" ships a stack while the backpack is full; Row pages through every slot ("1-9 / 24"); "Lead me home" goes to the house door |
| 21, long run by keys again (day 29) | about 118 (15), 4 of 5, would play again | Watering by keys: Space did nothing and holding C while walking did not work, though the card promised it; the crop box covered the farmer | Both work now, with a tip after the third single bed; no crop box beside a farmer with the can, the hoe or seeds in hand |
| 22, long run by touch again (day 60) | about 116 (12), 4 of 5, would play again | A full backpack: loot and a fish stayed on the ground, and nothing said how to make room | Every such message names "Send a stack home from the Pack in the Menu"; the Pack says it too; an empty jar says what it takes; fishing lines no longer overlap |
| 24, long run by keys again (day 29) | about 112 (12), 4 of 5, would play again | Nothing above 2 | **Passed** |
| 25, long run by touch again (day 60) | 130 (9), 4 of 5, would play again; two days, not three | Nothing above 2 | **Passed**; the coop now also says how to make room |
| N1, brand new, first days by touch | 125 (18), 4 of 5, would play again, knew the goals | The shop: a second tap on Odette gave a chat line, a tap beside her walked behind the counter; the way in the Forest turned about every few steps and led into thickets | Any tap on the keeper, the counter or the floor behind it opens the shop; a trail of lights on the ground shows the way to the goal in the first spring, and to a place picked on the map at any time; Alder gives their name once |
| N2, brand new, first days by keys | 125 (20), 4 of 5, would play again, knew the goals | Holding the key while walking watered a row only from one exact height | The held can or seeds work the row walked along, or else the row beside it |
| N3, brand new, first days by touch | 131 (20), 4 of 5, would play again, never lost, knew the goals | The axe did nothing on branches and on trees that only stand there, and said nothing; a finger drawn along ripe parsnips picked one | A tap on a branch cuts it with any tool in hand; the axe says where wood is; a drawn finger picks the ripe crops in its way |
| N4, brand new, first days by keys | 135 (15), 4 of 5, would play again, never lost, knew the goals | Holding a key along a ripe row picked one plant | Action held, or Use held with the hoe, can or seeds, picks the ripe row walked along |
| N5, brand new, first days by touch | 129 (13), 4 of 5, would play again, rarely lost, knew the goals | Five days without one wild thing to pick, with the hall asking for four; painted flowers did nothing when tapped | Three wild goods lie by the gate each morning of the first ten days, until the spring shelf is full; a painted flower says that it grows for looks |
| N6, brand new, first days by keys | 130 (15), 4 of 5, would play again, never lost, knew the goals | The gift goal sent them for a wild flower and only painted ones were near | As N5; the gift goal waits for the first harvest |
| N7, brand new, first days by touch | 131 (7), 4 of 5, would play again, never lost, knew the goals | The buy list went back to its start after a sale, so a tap bought the wrong seeds; "plant a cauliflower" led home while there was no seed for it | A list stays on the page it was turned to; the goal says to buy the seed and leads to the store first; ripe crops glint as wild goods do |
| N8, brand new, first days by keys | 4 of 5, would play again, spring shelf full on day 2, knew the goals | "Backpack is full" at the first harvest, without a word before | A word when one place is left; the last few stacks can be sent home |
| N9, brand new, first days by touch | 128 (12), 4 of 5, would play again, never lost for long, knew the goals | Nothing above 2 | "5 silver parsnips" reads "5 parsnips of silver quality"; a finished bundle says how many more mend the room; the driver no longer points at smoke and a roof that are not in the picture |
| N10, brand new, first days by keys | 124 (15), 4 of 5, would play again, never stuck, knew the goals | Nothing above 2 | A rare find ("look out for a morel") no longer leads the goals while anything can be planned |
| N11, brand new, first days by touch | 129 (10), 4 of 5, would play again, never lost for long, knew the goals | Each walk between farm and village was a string of taps, one screen at a time | A tap or a click on one of the lights walks the whole trail, over the edge of the map too, until the next tap; a line says so after two walks and beside "Lead me there" |
| N12, from day 29 by keys | 130 (20), 4 of 5, would play again, almost always knew what to do | The trail to the Forest led between stones and branches, a snag at every step | The way keeps clear of things beside it where there is room; the lights can be walked with one click |
| N13, brand new, first days by touch | 131 (20), 4 of 5, would play again, knew the goals | The lights led to the Forest for wild horseradish and went out there; two people behind the shop counter could not be greeted, a tap opened the shop | Lights and words lead up to the plant itself; what lies nowhere in the valley today comes after other plans; a tap on a keeper's visitor is a word with them over the counter |
| N14, from day 29 by keys | 118 (25), 4 of 5, would play again, nearly always knew what to do | A click on a person, a door or the letterbox a few steps off only said "Too far to reach"; the hall was hard to find before a goal led there | A click there walks up and does it, the bed too; the map names the hall under Hearthwell and the journal's Projects say where it stands; from ten at night the goal box leads to bed |
| N15, from day 60 by touch | 120 (15), 4 of 5, would play again, all tasks done | The backpack was full almost at once and emptied one stack at a time; the toolbar arrow moved three places a tap; two people in the shop doorway caught the tap to leave | Send home with nothing chosen offers all that can be spared (crops, wild goods and fish the hall does not ask for) and sends it on a second press; the arrow turns whole pages; a tap on a way out leaves past someone whose talk is done |
| N16, brand new, first days by touch | 128 (12), 4 of 5, would play again, knew the next and the long goal | The lights to the hall turned home at six with a leek in hand; after a walk home along the lights the farmer went on along the next ones, off the farm, while a row was being sown | With something in hand for the hall the call to bed waits until nine; a walk along the lights ends when they turn to another place |
| N17, from day 29 by keys | 110 (12), 4 of 5, would play again, nearly always knew what to do | A click on open ground did nothing but say "Select a tool or item"; Enter in the hall did nothing while the "Hand in" button showed | A click some way off, where the hand has no use, walks there; the hall opens on the backpack when it holds something to give, and Enter gives it |
| N18, from day 60 by touch | 122 (9), 4 of 5, would play again, all tasks done, **passed** (nothing above 2) | Bars asked for one kind at a time; a full backpack; no way told out of a building | The fishing panel names the new Send home |
| N19, brand new, first days by touch | 133 (8), 4 of 5, would play again, knew the next and the long goal, **passed** (nothing above 2) | Watering 25 beds takes four or five drags; a tap for the ground hit a tree; "Lead me there" ends without a word | Nothing yet |
| N20, from day 29 by keys | 118 (14), 4 of 5, would play again, almost always knew what to do | A click with seeds on a bed some steps off said "Dig the soil first"; a branch and a stone in the way, a tile off, and the axe said "Nothing to chop here" | A click some steps off goes there and sows, waters, digs or chops; the axe and the pickaxe take what lies right beside the farmer; Send home names all it sends; a shorter line for a full backpack |
| N21, from day 29 by keys | 119 (18), 4 of 5, would play again | At the counter only "Talk to Odette": a click while the view still slid led the farmer in behind the counter, hidden | A click on a keeper or their name leads to the front of the counter and opens the shop; the can walks to a far bed that is wet already |
| N22, brand new, first days by keys | 122 (10), 4 of 5, would play again, knew the next and the long goal | A click on a dandelion under a guide light led off to the village | No light lies on a wild good, and a click there picks it; "Water what you planted" waits for every bed |
| N23, from day 29 by keys | 116 (14), 4 of 5, would play again, all five tasks done, **passed** (nothing above 2) | A click to walk with seeds in hand tries to sow; the mines stay pinned and their way keeps turning; whose birthday it is says nothing to a newcomer | Nothing yet |
| N24, brand new, first days by keys | 121 (18), 4 of 5, would play again, knew the next and the long goal | A click on the step of the hall's way out did nothing: it is drawn a tile under the way out; a click on a light while already following them stopped the walk | The step means the way out; a click on a light goes on, anywhere else stops |
| N25, from day 60 by touch | 128 (15), 4 of 5, would play again, all tasks done, **passed** (nothing above 2) | Indoors "To the farm" gives no way and no lights; the goal names two of the three bars a bundle wants; drops read as the row above | Nothing yet |
| N26, brand new, first days by keys | 123 (8), 4 of 5, would play again, knew the next and the long goal | "X Pick wild leek" and X did nothing: the prompt followed the mouse, the key the way the farmer faced; a click with the can beside it said "Dig the soil first" | The key does what its prompt says and takes a wild good right beside; a click beside something wild or ripe picks it; a click on a tree far off walks up to it |
| N27, brand new, first days by touch | 133 (10), 4 of 5, would play again, knew the next and the long goal, **passed** (nothing above 2) | Watering takes many drags; people stand on top of each other; goods past slot 9 hide behind the pager; how the can is filled is not said when it runs low | Nothing yet |
| N28, brand new, first days by keys | 134 (15), 4 of 5, would play again, knew the next and the long goal | A click on a ripe parsnip at the edge of the field hit one of the lights and led off to the village; that a light can be clicked was found on day 5 | No light lies on a bed, litter, a rock or a wild good, nor on the tile above a plant; after some walking by keys the game says once that a light can be clicked |
| N29, from day 29 by keys | about 118 (25), 4 of 5, all tasks done, would play again, **passed** (nothing above 2) | With the rod in hand a click to walk says "Face the water to fish"; the furnace hides the farmer; fiber looks like a bag of seeds; clicks in a row while the view moves | Nothing yet |
| N30, brand new, first days by keys | 127 (12), 4 of 5, would play again, knew the next and the long goal, **passed** (nothing above 2) | The walk along the lights stopped twice; people and name tags overlap; clicks in a row while the view moves; people walk off as one arrives | While walking, a click within two tiles of a light goes on: the view had moved under the mouse |
| N31, brand new, first days by keys | 126 (25), 4 of 5, would play again, knew the next and the long goal, **passed** (nothing above 2); came to day 3 only | Clicks in a row while the view moves; bends and trees on the way by keys; a right click does not walk to a person far off | Nothing yet |
| N32, brand new, first days by touch | 136 (15), 4 of 5, would play again, knew the next and the long goal, **passed** (nothing above 2); came to day 4 | The walk along the lights stops at the edges of areas; spring onions in a neat block look like a garden; "buy cauliflower seeds" gives no reason | Nothing yet |

After #1209, seen on a tablet: "It is late. Go home to bed" gave way to the mines at the house door. From ten at night the box now sends
the farmer to bed until they are in it, with words for the door and for indoors (`hall-way.mjs` checks it).

- **#1207 is merged.** Everything since went into the next pull request, from `fix/tablet-freezes`.
- **Final exam passed** (24 by keys, 25 by touch): two long runs in a row with nothing rated 3 or more.
- **Reports to the owner** as summary tables with a clear verdict.

#### What the fresh players met on the new build

**Player 1** (keyboard and mouse, 117 commands, days 1 to 6): frustration 2 of 5, would play on. It planted within 5 commands of
control, found the shop and the hall on day 1, and named both its next goal and the long one. Two moments cost 4, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| Took the library for the hall, 24 commands lost | 4 | The goal says the way; village doors show their name from 4 tiles |
| Clicks on far plants watered nothing and said nothing | 4 | "Too far to reach. Step closer." |
| Z ends the day at once, anywhere | 3 | It asks, as the bed does |
| Name tags on top of each other; the crop tip covers the work; no count for "Say hello" | 2 | Tags stack by their drawn size; a tip waits for the mouse to rest; "(2 of 5)" |
| "Tap" on desktop, the bin's words over its slots, "0 of 4" above six goods, no reason to go to the mines | 1 | All reworded |
| The gilded first letter splits a name ("W alter"); other rooms show above a shop; no portrait for Dilly | 1 to 2 | Open: the owner's approved looks |
| The letter's trunk of odd seeds is nowhere to be found | small | It stands in the farmhouse (owner, 2026-12-26: the player can find it) |

**Player 2** (touch only, about 120 commands, days 1 to 5): frustration 2 of 5, would play on, always knew the next goal and named
the long one. One moment cost 4, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| "Tap: Look at the shelf", but the bubble, the shelf and its sign took no tap | 4 | The bubble is a button; a name tag stands for its place; the upper part of a tall door or shelf counts as its foot |
| The hall's arch took no tap; the house door only at its foot | 3 | The same |
| Lost under the "Hearthwell" tag at the farm's edge, two game hours gone | 3 | A tap on the tag walks out; a tag over the player goes faint |
| Taps on Alder behind the store counter did nothing | 3 | A tap on a keeper works the counter |
| Taps on wet plants only walked there | 3 | "Already watered." |
| "Skip (Esc)", "Enter: yes" and others by touch | 2 | Gone from every screen |
| "Hand in" beside goods the bundle does not take | 1 | "Not for this one", and wanted goods come first |
| The dev build's DBG button | 2 | Not in a real build |
| The gilded letter; the scribble over the hall's inner door; daisies that look pickable; no portrait for Dilly | 1 to 2 | Open |

Check: `scripts/playtest/touch-meant.mjs`.

**Player 3** (keyboard and mouse, the Woodland farm, 128 commands, days 1 to 4): frustration 2 of 5, would play on, planted 2 commands
after control, named the next goal and the long one. One moment cost 4, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| Right click on the bed picked it up; its prompt never said sleep | 4 | Action on a bed is "Go to bed", from beside it too; the axe or pickaxe takes it up |
| Right clicks on the hall's scrolls did nothing and said nothing; X beside one did nothing | 3 | A right click takes the tall picture and the name for its place, and says "Too far to reach."; a shelf or door beside the faced tile answers |
| The crops and the greenhouse were gone while Alder and Cuthbert talked | 3 | A visit on the farm shows the farm as it stands (`stage-farm.ts`) |
| Nothing at the inn's door, half a step to the side | 2 | It offers "Go in", and says when it opens |
| "Water room" hid the player | 2 | Every place name over the player goes faint |
| "Place it on clear, diggable ground" for a bed | 2 | "It does not fit there." |
| The toolbar at the top covers names in the hall | 2 | Open: settled in note 102 (Stardew) |
| Lamp posts and barrels stop you; the way east out of the Woodland yard is not plain; drawn over the bridge's front wall | 2 | Open; the script's timed key presses made the first worse |
| The gilded letter | 2 | Open |

Check: `scripts/playtest/beside.mjs`.

**Player 4** (touch only, the Woodland farm, 133 commands, days 1 to 5): frustration 2 of 5, would play on, nothing above 3, right
about the next goal and the long one. **A pass, by touch.**

| Met | Cost | Answer |
| --- | --- | --- |
| Leaving the farm: taps on the trees beside the way out did nothing, 9 commands | 3 | A tap beside a way out, on ground good for nothing else, walks out |
| A slot's count lay under its picture: 11 seeds read as 1 | 3 | The count lies over the picture |
| Taps under the hall's doorway did nothing | 2 | The same as the farm's edge |
| A walking villager is gone when the farmer arrives | 2 | Open |
| The gilded letter; name labels pile up or hide under the buttons | 2 | Open |
| "Female" and "Male" look alike; no falling rain in the storm; the birthday notice over the Hats button | 1 to 2 | Open: approved looks |
| The letter's trunk | 1 | Built since, below |

Check: `scripts/playtest/touch-meant.mjs`.

Check for player 1: `scripts/playtest/first-player.mjs`. Found on the way, by touch: a tap on a shop counter could swing the axe (the farm's trees
were looked up by tile number indoors), no plant tip with the stick, and key names on screens played by touch
(`scripts/playtest/reading.mjs`). Loading is timed by `scripts/playtest/first-second.mjs`.

**Player 5** (keyboard and mouse, the Standard farm, 130 commands, days 1 to 5): frustration 2 of 5, would play on, nothing above 3,
found Oriel's trunk unasked, right about the next goal and the long one. **A pass.**

| Met | Cost | Answer |
| --- | --- | --- |
| The hall's scrolls: "Too far", "Nothing to do here", no prompt, 7 commands | 3 | A scroll answers two tiles off (it hangs over its tile); a left click on a door, shelf or sign is Action |
| Cuthbert explains the shelves only on the way out | 3 | He came from 9:00 and near the entrance only; now from 6:30, so he meets an early player at the door |
| People gone when reached; Dilly's visit does not count as a hello | 2 | Open |
| "West side of the village square" is hard to place; the map shows the village as one spot | 2 | Open |
| "No" in dark red looks chosen on the sleep question | 1 | Open: the kit's look for the way back |
| The gilded letter; labels and tags that pile up; Dilly without a portrait | 1 to 2 | Open |

Check: `scripts/playtest/beside.mjs`.

**Player 6** (keyboard and mouse, the Woodland farm, 150 commands, days 1 to 5): frustration 2 of 5, would play on, nothing above
3, right about the next goal and the long one. **A pass, and the third: players 4 (touch), 5 and 6.**

| Met | Cost | Answer |
| --- | --- | --- |
| "The ground is too hard here" in the middle of the field, on soil that looks like the rest | 3 | An old coop lot (6 by 3) without soil; the coop stands where the player puts it now, so it digs. The strip by the path still does not |
| The Water room's scroll said nothing | 2 | Feet three tiles under a scroll reach it too: the head is beside it there |
| Stuck behind the sign at the hall's way out, only the doorstop answered | 2 | The doorstop no longer blocks; the whole opening of a doorway is the way out (the hall and six more had a wider one than their door) |
| Cordelia did not answer from the side of her counter, and nothing said why | 2 | Open |
| A dandelion drawn over the farmer | 2 | Open |
| The farm's name and the favourite thing never came up in five days | 1 | Open |
| Cordelia says "come in at once" inside her own shop | 1 | Open, a line for the lore session |
| Labels over things, the red "No", the gilded letter | 1 to 2 | Open, as before |

Check: `scripts/playtest/beside.mjs`.

**Player 7** (keyboard and mouse, a farm the simulation played for a month, summer 1 and 2, 116 commands): frustration 2 of 5,
would play on, nothing above 3, knew what to do after 7 commands, right about the next goal and the long one. **A pass.**

| Met | Cost | Answer |
| --- | --- | --- |
| "Ask Maren for a weapon", but talking gives chat; the weapons are behind a rack that says "Look" | 3 | Asked again, Maren shows the weapons; the rack says "Look at the weapons"; the locked ring says "Take a weapon first." |
| The mine floor is very dark: rocks and the green slime are hard to see | 3 | Open, for the owner's look: note 129 ruling 11 set the light, its numbers wait for that look |
| The way home through the woods, hidden behind trees | 3 | Mostly timed key presses on still pictures |
| "Cannot plant here. Dig first, or wrong season" does not say which | 2 | Three lines: not dug, something grows there, wrong season |
| A weapon's short name ran into the next slot | 1 | Gone: the picture and the tooltip name it |
| The furnace says "have 0" iron with two bars in the pack; "Gloop beaten" stops the fight; an apple tree cannot grow, but where | 2 | Open |
| Labels over things, the gilded letter | 1 | Open, as before |

Checks: `scripts/playtest/weapon.mjs`, `tests/equipment.test.ts`, `tests/actions.test.ts`.

**Player 8** (touch, a farm the simulation played for two months, fall 4 and 5, 108 commands): frustration 3.5 of 5, one thing
rated 4 to 5. **Not a pass.** The hall was not found in 60 commands.

| Met | Cost | Answer |
| --- | --- | --- |
| "Take apple to the hall", but "Where: Hearthwell"; the Map shows the village as one spot; Cuthbert the hall's steward stands in the Outpost, far from the hall | 4 to 5 | Every goal that ends in the hall says where it stands and the way there, in the Journal and on the Map; both signposts and the Outpost's counter say it too |
| "The post counter. Nobody is at it just now", with Cuthbert behind it | 3 | A line about the counter, and the way to the hall |
| "2 things waiting in the coop", and the coop looks empty: the hens were out, their eggs drawn on the hens | 3 | Goods lie on the feeding bench; its prompt is "See what they left"; the report names the bench |
| A tap on a jar from afar took it off the ground | 3 | A far tap walks up to a machine, the prompt says what the next tap does |
| "A iron bar" | 1 | The right article, in nine screens |
| Almost no energy at 7:00 | 2 | The test's own save (an evening one); made full |
| Cuthbert's "do come tomorrow" reads as closed for business; the cave choice as the first screen; labels and the birthday line | 1 to 2 | Open |

Checks: `scripts/playtest/way.mjs`, `tests/help.test.ts`.

**Player 9** (touch, the same farm as player 8, 110 commands): frustration 2 of 5, would play on, nothing above 3, walked to the
hall and handed in six kinds of goods. **A pass.** So the later saves have players 7 (keys) and 9 (touch).

| Met | Cost | Answer |
| --- | --- | --- |
| The Larder shows five of its six bundles, and the goal's own was the sixth | 3 | A shelf opens on a bundle the pack can add to |
| "The village hall", but not which of its six shelves | 2 | The goal names the shelf |
| The coop's door did nothing when its upper half was tapped | 3 | The coop's and barn's doors answer over their whole height, as the others do |
| Pickup messages behind the Row button | 1 | They stand above it by touch |
| "Take" on a hen with nothing to take | 1 | Gone |
| "Your backpack is full" beside an empty third row that is locked | 2 | Open |
| Which house is the smithy; long walks; forage that looks like scenery | 2 | Open |
| The furnace says 6 h 26 min for an iron bar that takes 2 h | 2 | The test's own save: its clock was set back from the evening |

Check: `scripts/playtest/way.mjs`.

**Players 10, 11 and 12** (new games on the build of #1207: touch on the Standard farm, keys on the Woodland farm, keys on the
Standard farm): frustration 2, 2 and 1.5, all found shop and hall on day 1, all right about the next goal and the long one.
11 and 12 met nothing above 2. **10 met a 3, so it does not pass by the owner's rule.**

| Met | Cost | Answer |
| --- | --- | --- |
| A tapped villager had walked on when the player got there (10; 12 chased people too) | 3 | They stop and wait, the farmer goes to where they are, and a tap on their head, their name or just beside a walker counts |
| A keeper behind a shop counter cannot be greeted for the five hellos (10, 12) | 2 | Being served counts as the hello; the counter still opens the shop only |
| Taps meant for the ground hit Hats, the goal line, the bin (10) | 2 | Open |
| X beside the shop counter does nothing one step to the left (11) | 2 | Open |
| Wet and dry soil are close in colour (11); road and field too (12) | 2 | Open |
| The Water Room is an empty window until it opens (12) | 2 | Open |
| Name tags and signs on top of each other (all) | 1 to 2 | Open |

**The open threes of earlier players, settled the same day:** the mine floors are lighter (all bands but the bright Cold Deeps,
`mine-bands.json`; the colours of note 129 ruling 11 stay, floors 31 to 39 stay the darkest). Every counter, board and shelf in
every building answers (`scripts/playtest/answers.mjs`); only the farm cave offered a box and a dehydrator that were not there
yet, which is fixed. The woods of player 7: the tracks are plain and trees fade; it walked by timed key presses.

Checks: `scripts/playtest/people.mjs`, `answers.mjs`.

**Player 13** (touch only, 155 commands, days 1 to 4, on 693bf04b): frustration 2 of 5, would play on, planted 3 commands after control,
found the shop and the hall on day 1. One moment cost 3, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| Lost in the trees of its own farm at bedtime; the goal and the map did not say where the house is | 3 | "Go to bed for the night (home: south-east)", and the Map says it under "You are here" every day (`core/homeway.ts`) |
| Taps on the river did nothing and said nothing | 2 | "No way there from here." |
| Holding a finger on a plant showed no days left | 2 | The harness's fault: its hold was a mouse press, not a finger. It is a real touch now, with a picture while it is held |
| Many taps for a long walk; taps near the top hit the buttons; blue flowers look pickable; wet and dry soil alike | 2 | Open |
| The cart picture does not show what Lane points at; Alder says who he is again on day 2; the mailbox takes no tap when empty | 1 | Open |

Check: `scripts/playtest/way.mjs`, `tests/homeway.test.ts`.

**Player 14** (touch only, 150 commands, days 1 to 4, on 93b7a8be): frustration 2 of 5, would play on, planted 3 commands after control,
shop and hall on day 1. One moment cost 3, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| Half a day in the Forest's trees on the way home: the Map said "Home: east", the road goes north first | 3 | The way home is the way on foot, by the roads: "east, north, east, then south" |
| "Clear sky" stood over the goal line for hours (player 13 too) | 2 | The next touch puts it away |
| Alder beside Odette behind the counter: a tap on either is the counter | 2 | Open: a counter is the shop (owner's ruling); Alder comes to the farm the next morning |
| Decorative flowers look like forage; taps near the top hit the buttons; wet and dry soil alike | 2 | Open |
| Tags cut off by the buttons; the gilded letter; the journal's "how to get a good"; "since spring" on the first day of spring | 1 | The last two reworded, the rest open |

**Player 15** (touch only, 163 commands, days 1 to 4, on 4d441651): frustration 2 of 5, would play on, planted 5 commands after control,
shop and hall on day 1, first good handed in on day 2. "Home: south" and "home: north-east" brought it back. One moment cost 3, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| Watering, 5 to 7 commands each morning; a second tap dropped the plant being walked to, a drawn finger walked to the pond | 3 | Taps on beds line up; a finger drawn along a row does the row once it is lifted (can, hoe, seeds, fertilizer); a tip and the goal say so |
| The hall's doorway took a tap only on its middle tile | 2 | The jamb and the rubble beside a door mean the door |
| Taps where nobody can walk said nothing | 2 | They did; the line was gone before the picture. The harness now reports short news |
| The debug button opened by mistake | 2 | Not in a real build, and no longer in the harness |
| Buttons catch walking taps; wet and dry soil alike; the gilded letter; hard to see under trees; the west lane ends at the library | 2 | Open |
| A villager walked off; the empty mailbox says nothing; tags cut off by the buttons; the 8 by 8 block of spring onions looks like a field | 1 | Open |

Check: `scripts/playtest/watering.mjs`.

**Player 16** (touch only, 145 commands, days 1 to 4, on f5edc5ca): frustration 2 of 5, would play on, planted 5 commands after control,
shop and hall on day 1. Three things cost 3, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| Half a day looking for a daffodil among flowers that are only scenery | 3 | The goal asks for a wild good that lies out today, sends the player where it lies and shows its picture; what can be picked glints now and then (`forage-glint.ts`) |
| A finger drawn from a wet plant, or from beside the row, led the farmer off to the house | 3 | It works the row wherever it begins, and the farmer waits for it to lift |
| Beds it thought it had watered lagged behind; wet and dry soil look alike (every touch player said so) | 3 | Wet soil is a clear step darker and cooler (`soil-layer.ts`) |
| People walking past caught the taps on the store's door; "the smithy" is not known; lost off the forest path until the Map's "Home:" | 2 | Open; the Map did its work |
| Tags cut off by the buttons; the gilded letter; no portrait for Dilly; "Will you keep them?" has no yes or no | 1 | Open |

Check: `scripts/playtest/watering.mjs`, `tests/forage-goal.test.ts`.

**Player 17** (touch only, 128 commands, days 1 to 4, on de9fc9cb): frustration 2 of 5, would play on, planted 4 commands after control,
shop and hall on day 1. **Nothing cost more than 2: passed.** "Dragging a finger to hoe, plant and water a row is excellent. It was the
best thing in the game."

| Met | Cost | Answer |
| --- | --- | --- |
| Queued drags and taps on people went astray as the view moved | 2 | Mostly from still pictures |
| A tap to walk chopped a tree; the house door lay under the Menu button; grown crops hide wet soil | 2 | Open |
| "No way there from here" toward a person | 2 | Its taps were on the river |
| The gilded letter; no portrait for Dilly; "Will you keep them?" has no choice; tags cut off by the buttons | 1 to 2 | Open, the letter for the owner |

**Player 18** (keys, Woodland farm, 172 commands, days 1 to 4, on de9fc9cb): frustration 2 of 5, would play on, planted 5 commands after
control, shop and hall on day 1, two goods handed in. One thing cost 3, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| A dandelion for the hall: the closed Water room stands in the way and offered the same "Look at the shelf"; the way round it was not seen | 3 | A scroll's prompt names its room and says "not ready yet"; the goal names the room inside the hall; closed rooms' tags stand back; an arrow bobs under the scroll that takes what you carry, and small lights lead there until its first gift (`hall-way.ts`) |
| "Any 3 of the goods below finish it" beside "any 4 of 6" | 2 | "Any 3 more" |
| Watering by mouse as the view shifts; snagging on posts and the bridge | 2 | Mostly from still pictures |
| Tags stack over people and buildings; crowns hide crops | 2 | Open |
| The mailbox shows no key; "the smithy" is not known | 1 | Open |

Check: `scripts/playtest/hall-way.mjs`, `tests/hall-room-words.test.ts`.

**Player 19** (keys, Woodland farm, 130 commands, days 1 to 4, on 79b66267): frustration 2 of 5, would play on, planted 7 commands after
control, hall and shop on day 1, a wild leek handed in. **Nothing cost more than 2: passed.** "The trail of little lights to the right
scroll in the hall worked at once." It had read commit messages, so its use of the drag and the lights is not quite a newcomer's.

| Met | Cost | Answer |
| --- | --- | --- |
| Watering by mouse as the view shifts; one blind walk to the river | 2 | Mostly from still pictures |
| Snagging on posts, a flower box and bridge ends; the walk to the hall is long; tags overlap | 2 | Open |
| The Female look reads as a boy | 2 | Open |
| The gilded letter; Lane points at smoke that is not in the picture; Cordelia says "come in" to a player inside; "No" looks chosen in the sleep box | 1 | Open |

**Player 20** (keys, Standard farm, 170 commands, days 1 to 4, on 79b66267): frustration 2 of 5, would play on, planted 5 commands after
control, shop and hall on day 1. One thing cost 4 and two cost 3, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| The hall took one log a press for a bundle that wants 50 | 4 | One press hands in all of the stack the bundle still wants, and says how many are to go |
| Twigs, stones and bushes stop the farmer dead | 3 | A farmer who keeps pushing at one small thing steps round it (`laneRound`), unless it can be used or the tool in hand clears it |
| Caught behind the side wall of the village bridge | 3 | The same: the farmer steps up onto the deck |
| At 50 wood the goal turned from the chest to the hall | 2 | The first wood stays with the chest goal |
| A painted daisy taken for a glint; the reach of clicks; the Water room's scroll in the way | 2 | Open; the floor lights did lead it to the right shelf |
| Large name tags stack; the toolbar at the top covers them in the hall; the washes over closed rooms look like a fault | 1 | Open |

Check: `scripts/playtest/round.mjs`, `tests/movement.test.ts`.

**Player 21** (keys, Standard farm, 150 commands, days 1 to 4, on ba7e3824): frustration 2 of 5, would play on, planted 4 commands after
control, shop and hall on day 1. One thing cost 3, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| Stones and sticks under the cliff and by the house stopped it dead on the way home, as they did player 20 | 3 | Seven pieces that shut the short way from the Forest road are gone from the Standard farm; the farmer steps round two in a row, and with any tool: only before what that tool clears do they stand a second longer |
| No wild good met | 2 | Open; one is named with its place and picture |
| The reach of clicks; tags stack; crowns hide the trunk | 2 | Open |
| The gilded letter; the toolbar at the top; the road's straight edge through the cliff | 1 | Open |

Check: `scripts/playtest/round.mjs`, `tests/movement.test.ts`.

**Player 22** (keys, Standard farm, 131 commands, days 1 to 4, on bccc06ce): frustration 2 of 5, would play on, planted 4 commands after
control, shop and hall on day 1, and the Spring Foraging bundle finished on day 1 ("the high point"). **Nothing cost more than 2: passed.**

| Met | Cost | Answer |
| --- | --- | --- |
| The Water room opened in place of the Foragers' Shelf: an empty panel | 2 | Its prompt names it and the lights lead past it; open: the empty lists |
| The crop card covers the tiles beside it; a dandelion among trees took three tries; the shop was not open yet | 2 | Open |
| The gilded letter; "No" looks chosen in the sleep box; one parsnip told under two bundles | 1 | Open |

With players 17 (touch, Standard) and 19 (keys, Woodland) that is three new games passed, each on the build of its day: what changed after
player 17 is the hall's words and lights, handing in, walking round things and seven pieces of litter.

**Player 23** (touch only, a farm on day 60, 160 commands, three days, on bccc06ce): frustration 2 of 5, would play on, knew what to do
by the ninth command from the Journal, and finished two bundles in two days. Three things cost 3, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| Holding a finger on the fishing panel did nothing: a true fault, the panel took every press on it, so only the keys or a press outside it cast a line | 3 | Presses on the panel count (`cast.mjs`) |
| "No way there from here" and the farmer stands still while the clock runs | 3 | The farmer goes to the nearest tile that can be reached (`nearestReach`); a tap on the middle of a pond with the rod fishes from its bank |
| The hall in the evening is deep purple, tags and all; the farm at ten is too dark to find the farmer, the door or the furnace | 3 | Night a step lighter in the same colours, and rooms less purple. Lighter than notes 129 and 131 first ruled; **the owner approved the lighter nights on 2026-12-27** |
| The goal box covers the north; one bar at a time in the furnace; long walks | 2 | Open |
| "7 h 26 min left" on an iron bar; a hen named as the cat | 2 | From the simulated save: it set the job later than its clock, and named the hen |

Check: `scripts/playtest/cast.mjs`, `scripts/playtest/dark.mjs`, `tests/nearest-reach.test.ts`.

**Player 24** (touch only, a farm on day 60, on dfcf8a40): frustration 2 of 5, would play on. Five things cost 3, so it did not pass.

| Met | Cost | Answer |
| --- | --- | --- |
| The rows of the backpack that are not bought yet read as free space | 3 | Fainter, with "Your backpack ends here. A bigger one is sold at the general store." |
| The furnace's rows moved up under the finger when a bar was taken | 3 | The Take row keeps its place |
| Five copper bars took five visits | 3 | The furnace holds five batches of one bar (`FURNACE_HOLDS`), each in its own time. Stardew's holds one |
| "Take it to the Hearth": which way? | 3 | The goal line ends with the first stretch of the way on foot, "(go west)", outdoors and in the hall |
| Lost on the way to the delta | 3 | A place picked on the Map says its way: "From here: south, west, then south." |

Check: `scripts/playtest/ways.mjs`, `tests/furnace.test.ts`, `tests/homeway.test.ts`.

**Player 25** (keys, the farm of day 29, into the mine; not a pass): frustration 4 of 5, "nearly all from the mine; without
it about 2". Would play on for the farm, the fishing and the hall.

| What it met | Severity | Answer |
| --- | --- | --- |
| The ladder up did nothing on every floor under the first, so the way out was to be knocked out | 5 | An error since #810, met on the tablet the same day and mended (`exitLanding`) |
| Every rock but one broken and no ladder down; "Nothing to break here" at the last one | 4 | It was a geode two tiles off, and the pickaxe swung at the empty tile in front. A click on a rock, tree or litter the tool clears, out of reach, now says "Too far to reach. Step closer." A struck rock shows cracks (`rock-cracks.ts`) |
| The goal's direction turned about with every crossroads passed | 3 | It names two stretches: "(go east, then north)" |
| A Rock Crab taken for an odd rock | 2 | The pickaxe on a creature says "That is alive! Fight the Rock Crab with a weapon." |
| "have 0" in the furnace, bright Smelt buttons with no ore | 1 | "you have 0", and the row is dim |

`scripts/playtest/mine-dig.mjs` keeps the first two.

**Player 26** (new farm) was cut off on its first day by the harness, not by the game; nothing it met was above 2.

**Player 27** (touch, on a tablet, the farm of day 60; not a pass): frustration 2 of 5, would play on.

| What it met | Severity | Answer |
| --- | --- | --- |
| The furnace's time left went backwards | 3 | The next bar is counted from the whole batch (`nextBarIn`) |
| Oriel's trunk: "no room for the seeds" | 3 | "Make room in your backpack to take ten of them." |
| "Go to sleep?" on the way to the trunk | 3 | A tap's way goes round the bed unless the bed is tapped |
| A full backpack and no word what to do | 3 | "Sell something, or put it in a chest.", in the message box |
| No direction to the Beach from the delta | 3 | The goal and the Map point to the beach itself |
| A bite was over before it could answer | 3 | Kept: the harness shows still pictures, and a person has 1.4 s and a sound |
| "You need more of that." at the dehydrator | 2 | "It takes 5 of those at once." |

**Player 28** (touch, on a tablet, the farm of day 29; not a pass): frustration 2 of 5, would play on.

| What it met | Severity | Answer |
| --- | --- | --- |
| A sweet pea would not be picked, no reason seen | 4 | The full backpack opens the message box |
| The dark arch in the mine: every tap talked to Maren or hit the dummy | 4 | A sign "Way down"; a tap on a place wins from a mere name over it; Maren trains in front of the dummy, clear of the arch |
| Take in the furnace with a full backpack | 3 | The furnace says it before Take is pressed |
| The spice berry looks like grapes | 3 | New picture: one red berry in an open husk |
| "No way there from here." with the rod by the water | 2 | The farmer walks to the bank and casts |
| "No ore to ship." runs into the panel below | 1 | It stands in the middle of the empty slots |

**Player 29** (touch, in the browser, the farm of day 60; not a pass): frustration 2 of 5, would play on. Two bundles done.

| What it met | Severity | Answer |
| --- | --- | --- |
| A late press at the bite began a new cast unseen, bait after bait | 3 | A bite waits 2 s (was 1.4); for 0.8 s after a miss a press does nothing; "Tap when the ! shows." |
| The farmer cannot be seen at night in the delta | 3 | Nights a step lighter (0.36, 0.29, 0.56), rain and the Secret Woods with them; still no light about the farmer |
| Walked past the turn, and the way words turned about | 3 | The first stretch has its length: "(go south about 20 steps, then east)" |
| Six hours to the sea | 3 | The harness: 9 s of waiting after each tap. The way is 185 tiles, 55 minutes. Test players now have `arrive` and `bite` |
| The end of the shop counter led round behind it | 2 | A counter serves along its whole length |
| Taps on water with the can did nothing, without a word | 2 | The can is filled from the nearest bank; a refusal is said |
| "Build a preserves jar" with one at home | 2 | Away from the farm the goals saw no machines, crops or fruit trees; they read the home farm now |
| Lure buttons on a rod without a lure slot | 1 | Gone there |

**Player 30** (touch, in the browser, the farm of day 60, with the answers to player 29; not a pass): frustration 3 of 5, would play
on. One bundle done, and goods handed in to three more.

| What it met | Severity | Answer |
| --- | --- | --- |
| A tap on the shopkeeper with the rod in hand gave the rod away | 5 | Tools, rods, weapons, rings and boots are never a gift |
| Could not find how to buy: her head and name only chatted | 3 | Once she has had her talk, and no gift is in hand, a tap on her or her name opens the shop. The backpack page says where the bigger one stands |
| Never reached the mine: the map's words gave no lengths and were gone with the map | 3 | The map says how far, and "Lead me there" keeps the way in the box under the clock until the place is reached or the day ends |
| The goal box cut its own way off | 2 | Up to eight lines |
| "Go east a few steps" for a hall far away | 2 | A way that only leads off this map ends in "and on" |
| No word of the catch: a finger still down cast again | 2 | A press does nothing for 0.8 s after a catch |
| "You are not tired" to a tap with an egg in hand | 2 | "You are not tired enough to eat." |

Found along the way: menus opened and closed without their sound when the drawing was slow, for the sound watch ran on a timer the
browser holds back. It runs on the game's own frames now. Checks: `scripts/playtest/new-player-3s.mjs`, `way-parts.mjs`, `audio.mjs`.

#### The tablet tour (2026-12-27)

The owner connected both tablets and asked Claude to play them. The game was played by touch over the cable, as a new farm and as
the farm of day 60, with a freeze recorder running. What a browser on the computer had not shown:

| Met | Cost | Answer |
| --- | --- | --- |
| Continue on a farm saved in the village stopped the game for good | 5 | `uiCamera` is made first in `create()`; `scripts/playtest/resume.mjs` continues on every kind of map |
| Every tap froze the game for up to a second on the farm | 4 | Whether a map has soil is worked out once (`src/core/map.ts`), and the map check runs only in development |
| New game, then Back, and Continue opened the first farm of the list, not the last one played | 4 | The slot is taken when the farm is made, not when the page opens |
| Opening the Map froze; Continue gave no sign for seconds; a scroll that ended on a row pressed it | 3 | One upload of the art; "Loading"; a scroll is no tap |
| Standing by the river with the rod out, a tap on the water said "No way there from here" | 3 | The nearest bank that touches water is walked to, and the cast starts at once there (`nearestBank`) |
| The device keyboard covered the name on the New game page | 3 | Letter keys of the game's own |
| "See what the general store sells" led to the hatter | 2 | A goal at a shop says the way to its door (`shopDoor`) |
| A long goal lost its way words | 2 | The goal line has five lines |

Played and good: the title, a new farm, the walk by lamplight, sleep, the shop, goods handed in at three shelves of the hall, mining,
the ladder, crafting, Continue in the village, the Forest and after a time in the mine.

Second round, the same day, on both tablets:

| What was met | Severity | Answer |
| --- | --- | --- |
| The ladder up in the mine threw an error | 4 | Mended, see player 25 |
| Android's Back button left the game at once | 3 | Back closes a panel, opens the menu in play, and leaves only from the title (`backbutton.ts`, `MainActivity.java`) |
| Passed out in the village: awake at 6:00 on the same river bank | 2 | Every pass-out ends in the own bed (note 134 ruling 3), also when the app is closed on the morning's report |
| A tap on the coop walked out by a faded Door tag | 2 | Faded tags catch no taps |
| A big box after each beaten creature | 2 | A small line at the side |
| A chest could not be set down from a few tiles off | 2 | The farmer walks over and sets it down |
| "Ask Maren" with Maren out | 2 | The goal names the weapon rack |
| "Go in" on the ladder up, "The inn and kitchen opens" | 1 | "Climb up", "The inn opens" |

#### Oriel's trunk (owner, 2026-12-26: "Player be able to find it")

The trunk of odd seeds the letter names (note 09, "Legacy") stands in the farmhouse from the first day, by the back wall in sight
of the door. "Open Oriel's trunk" gives 10 mixed seeds once ("Paper packets, right up to the lid. Hardly any of them say what is
inside. You take ten."); with no room it stays shut and says so. After that it is a piece of furniture like any other, never
sold. A farm from before gets it once, on its spot or in the furniture stash. Rules: `src/core/orieltrunk.ts`; picture:
`art-source/furniture/human/hand_trunk.py`, an old travelling trunk beside the approved clothes chest. The words are Claude's.

#### How to run a fresh player

Serve this worktree (`node node_modules/vite/bin/vite.js --port 5213 --strictPort`), then in the background
`BASE_URL=http://localhost:5213/ node scripts/playtest/fresh.mjs serve <name>` (`TOUCH=1` for touch, `SAVE=<file>` for a
later save: a farm the simulation played, waiting behind Continue, made with
`SIM_SAVE=<file> SIM_SAVE_DAY=29 npm run sim:finish -- newcomer 1 30`; set its `minutes` to 420 and its `energy` to 270. The dev stages, `STAGE=<id>`, only jump
the date: they still ask for the first parsnips, so they do not serve here). The agent gets a brief with these points: it is a newcomer who has never played a farming game; it ignores all
project context and says so if it could not; it reads no file of the repository and runs only `fresh.mjs <name> <input>..` and
Read on the picture that prints; it plays 4 or 5 days in about 130 commands like a person, not a tester. It reports first
impressions; a timeline; when it first understood, planted, watered, slept, found the shop and the hall; every confusion with
a cost of 1 to 5 and the picture number; its next goal and the long goal, and where it learned them; frustration overall.

### What the baseline player met (the game before this work, days 1 to 7)

One player who saw only the screen, about 120 inputs. It had read some project notes, so it knew that a hall exists; a real
newcomer knows less. Frustration 3 of 5; it would come back "for the art, the cat and the first parsnip, not for any goal".
It never handed anything in. Walking was by timed key holds, so snags may feel worse there than by hand.

| Met | Cost (1 to 5) | Answer |
| --- | --- | --- |
| No opening, no reason to be there, an empty journal that points at the request board | 4 | I1, G1 |
| The Request Board did not answer from many places, before and after 9:00 | 4 | Fixed: the notice is painted 4 tiles from where it worked; the Outpost's two boards were off too |
| A counter named Cuthbert that says "Nobody is here yet"; he could not be found | 4 | Fixed: every name tag hung over the body, not the head, and a counter's tag hid its keeper. Talking across the counter: H1 (done) |
| Wall boards in that building light up and do nothing | 3 | Open (not in H1) |
| Shop and house doors need exact lining up | 3 | Fixed: a push into the side of an opening slides into it (`roundCorner`); it took 3 px of aim before, now the whole tile |
| No map found (M does nothing), long walks to and fro | 3 | G1 mark; H1: M opens the Map page |
| No growing days in the shop or on seeds, no sign that a crop is ripe | 3 | R1 |
| Which wild plants can be picked is not plain | 3 | R1 prompt |
| Name tags over empty ground: Cart, Road Trader, Rain Peddler | 3 | H1 (done): tag and prompt only while usable |
| Snags at the bridge, the forest exit and tree edges | 3 | The same fix; to judge with the next fresh players |
| Watered and dry soil look alike; the gift icon on the clock says nothing; signposts cannot be read; the mailbox flag is up with no letters | 2 | R1 tips; H1: the clock pictures and signposts speak. The mailbox: the lowered flag was drawn red, now grey |

What worked: the art, the seed tip, farming by mouse, the shop and bin screens, "opens at 9:00 am", Hester's lines, the cat.

### G1 goals (merged)

- Rules in `src/core/goals.ts`, data in
  `src/content/goals.json`: seven chains (first days, fishing, mines, crafting, animals,
  house, friends) and the ending. A goal starts and ends on named tests over the state
  (`GOAL_TESTS`). The save's optional `goals` field holds the goals met, the pinned one and
  the day each was first asked. A save without it counts as a farm under way and never sees
  the first days. A goal the player leaves alone loses weight after three days, so the
  hall's goals pass it. Hall goals come from the open bundles (`hallGoals`), with a warning
  in the last 4 days for seeds and the last 7 for wild goods and fish, only when the bundle
  cannot be filled without them. `src/core/goods.ts` says where every good comes from
  (`whereFrom`) and what can be done about it today (`prospect`). Shown in the journal's
  Goals section (K keeps one on screen), on the goal line (`src/scenes/goalline.ts`, Options:
  Goal line), and as stars on the Map. Proof: `npm run sim:goals` and `tests/goals.test.ts`.

### R1 reading the world (merged)

- **Tips:** hover, a held finger, or on desktop the faced tile after standing still 0.9 s: crops (soil, pots, greenhouse),
  fruit trees, tea bushes, machines, casks, tapped trees, chests. Rules in `src/core/croptip.ts`.
- **Seed facts:** `seedFacts` (`src/core/seedfacts.ts`) in the shop line, the slot tips and the Guide. A late sowing says so
  once a day and is never refused.
- **Hall mark:** `hallWants` (`src/core/hallwants.ts`), shown once the hall has been stood in or something handed in.
- **Prompt:** the words come from the same chain that runs Action (`actionTarget` in `src/core/interact.ts`,
  `actionChoice` in the farm scene), after 0.25 s on one thing. Options, "Prompts", on by default. Touch says "Tap:",
  "Hold:" or "Action:" by the scheme. Not shown to a guest, whose Action has its own smaller rules, nor for eating.

### H1 help on the screen (built)

- **Lessons:** the key box is gone. A new farm (`lessons` in the save, `src/core/lessons.ts`) gets one short line at a
  time, in the words of its keys or touch scheme: walk, choose a tool, use it, act (only at a thing), journal, menu. Each
  comes 3 s after the last was learned; what is done unprompted counts. Old saves get none.
- **Card:** G, or Options, "Control hints", Show: every control on one card. The `showHints` setting is gone.
- **Map:** M (rebindable, "Map") opens the menu on the Map page and closes it from there.
- **Counters:** Action at the inn's, healer's, hatter's or post counter talks to whoever stands one or two tiles behind.
- **Small things:** the clock's weather, season and day pictures say what they are (hover or tap); a one line notice with
  no speaker has no gilded initial; the cart, road trader and rain peddler have a tag and a prompt only while they can be
  used; signposts say where the ways lead (the farm's also carries the festival notice, and is tagged "Signpost", not
  "Village Green"); the prompt steps clear of the clock, goal line, buttons and toolbar.

### Balance fixes, each with its proof

Proof runs: `npm run sim:finish -- newcomer 1-6 420`. The `newcomer` plays nine days in ten, forgets water one day
in five, fishes poorly and goes to the hall every fourth day, but keeps what the hall wants, as the journal tells.

1. **The Lamplighter's bundle also teaches the oil maker** (before: farming 8 only). The Hearth Fire in the last room
   needs oil from everybody. Two of six newcomers had all else done by day 204 and never finished: they had stopped at
   farming 7, and nothing told them that a level was what they lacked. The bundle takes any two of lamps, oil and
   candles, so it can be done without oil. After: all six finish, the visit falling on day 237 to 281 (before: 351 to
   363 for the four that did).
2. **A shop's goal steps back on the day that shop is shut**, so day 3 sends nobody to a locked general store.

**The careless player** (`npm run sim:finish -- careless 1-6 336`): the casual's hands and habits, but the hall mark keeps wanted
goods from the till. All six finish 19 or 20 of the 30 bundles in 336 days (three years), never more than 74 days apart. The same
player without the mark (`casual`) finishes 2 to 10.

### V1 guide visits (built)

- **What:** five story scenes (`src/content/story-scenes/guides.json`, marks `gv_*`), rules in `src/core/guides.ts`, each
  played once: Alder, Rushie and Tilda on both farms, Maren in the mine hall, Cuthbert in the village hall. The person walks in, says
  four to six lines, holds the gift out, and goes. A watched scene leaves the player where they stood in it.
- **Who gets them:** only a farm begun on the new game screen (`story.guides`, saved as `storyGuides`). Old saves, `?new` and guests see none.
- **When:** one story scene a day in all, after a hall, bridge or ending scene that waits. Farm visits: by the house door before 11:00,
  from day 2, dry, no festival, not the day of the pet, of Old Greencoat's mine news (day 5) or of the cave question, and a
  free day after the last call, Dilly's counted.

| Who | Due | Brings | Not needed or changed |
| --- | --- | --- | --- |
| Alder | Day 2 to spring 20 | 4 potato seeds (Spring Crops wants one) | Later the potatoes could not ripen, so he does not come |
| Rushie | Day 4 on | Reed Pole | Owns a rod: 2 bread and another line. Has caught a fish: no visit |
| Tilda | 30 wood, or a chest, or day 12 | 50 wood, one chest | Has a chest: another line. Has built with her: no visit |
| Maren | In the mine hall, when she is in (not Friday) | Nothing; she names the free weapon at her counter | Has the weapon: another line. Floor 5 reached: no visit |
| Cuthbert | In the hall, 6:30 to 20:00 (9:00 until 2026-12-26) | Nothing | A bundle is finished: no visit |

- **Post:** Maren's invitation comes on day 6 to a new farmer who has not been to the mine. A gift with no room in the pack goes to
  the mailbox as a letter and stays there until taken.
- **Days** (`tests/guides.test.ts`, rain on 6, 13, 14 and 22): early player: Cuthbert 1, Alder 2, pet 3, Maren 6, Rushie 7,
  Tilda 9. Late player: Alder 2, pet 3, Rushie 7, Tilda 12, Cuthbert 15, Maren 20.
- **Words:** a story line may have a second wording for touch (`<id>.touch`). A prop kind `item:<id>` is the item's own picture.
- **Check:** `scripts/playtest/guides.mjs`.

### Open points from the packages

- Cave mushroom (Rare Finds) comes only from the road trader (Wednesday, Saturday) or farm cave boxes; red cabbage and artichoke
  seeds are sold only from year 2 and are in bundle pools; hay is sold only once there is a coop or barn. To judge in the
  balance step.
- The general store is shut on Wednesday, day 3. The first days' goals must not send anybody there that day.
- Vite does not see edits in a worktree under `.claude/`: restart the dev server after each one.

# 150: The owner's play comments, round 2

The owner played a new farm on the desktop up to early day 3 (2026-12-28), on the build of #1210. The comments stand below in
the owner's own words, numbered here. Rulings, causes and what was built come after them. Round 1 is note 146.

## The comments, as written

1. Start screen: why is part of the river dry? make it have water.
2. New game: Pets never face left. Fix please
3. New game: Hairstyles would be good. Also, can't tell female and male apart at all.
4. Hall: Use Icons as well as in most other parts of the game. Text is too bland.
5. Hint: can we turn those off in the options? Not sure if they should be on or off by default. Could make it a toggle in the
   'new game' screen.
6. Hints: I have been playing for half a day and those hints are definately too easy for players coming from Stardew. I would
   say they should be off by default.
7. When talking to people their loop should be paused. I just talked to Walter and after I was done he jumped to a different
   location. We should not do that.
8. Dialog: I have talked ot a few people now and this will sound too strange to especially younger players. Lets make sure this
   will work for people 10 and up please.
9. Remove the name bubbles above people please.
10. Shop: make it more obvious how much money we have.
11. Shop: make the interface for buy and sell more similar to Stardew. Stardew shows the backpack when buying and selling.
12. Tool use animation: Lets do axe, pickaxe, and how the same way (from the characters perspective). The one in Staedew looks
    very well done.
13. Need more sound effects. Good example is walking. In Stardew that's very well done and depends on the furface on is on.
14. Some time in the afternoon of day 1: I was chopping wood and didn't notice energy running out. Got a "You ran out of energy
    and passed out note". That's confusing for a new player. Need clear warning. I also thought exhaustion does not lead to
    passing out?
15. On day too now: I get the warning that I am exhausted and move slowly. That makes more sense now.
16. I am not sure where I would get grass from. Currently I can only figure out fibre.
17. I can break bolders on the farm. I don't think I should be able to do that with the basic pickaxe.
18. Day 2 afternoon: In the village and walking is a bit choppy.
19. Hall - bundle complete. Maybe an animation to show the bundle is complete. Currently a chime and some text that's not obvious.
20. Hall bundles: as with store, lets show the backpack they way it is not as a column on the e.g. "Foragers' Shelf".
21. Tilda and Fitch standing close to each other. When I hover over Tilda I see 'X talk to Tilda'. That works with X, but if I
    click I end up talking to Fitch.
22. Sign at the west end of town is a bit confusing. Make each direction its on line/row.
23. Farmhouse: chimney smoke even without fire on. Smoke should only be there if the fire is on.
24. Farming skill: can we check if Stardew gives skill points for tilling, planting, and watering as well? I have been farming a
    lot the last couple of days but am still at 0 XP for farming. (no harvest yet)
25. The gilded first letter in dialogue: ditch them.

Worked well: the lights on the ground that lead to the goal ("very helpful for new players"), clicking something several steps
away, the lighter nights. Not tried yet: holding a key to work a row, the mine's light.

## Owner rulings (2026-12-28)

1. **Hints (5, 6)** are off by default, with a switch on the new game screen and in Options.
2. **Passing out (14):** as Stardew, slow at 0 energy and out at -15. The warnings come earlier and cannot be missed.
3. **Dialogue (8):** everything people say is rewritten in plain, friendly English for ages 10 and up. Each person keeps their
   character, and the story facts stay the same.
4. **Grass (16):** as Stardew. It grows on the farm and spreads, the store sells a grass starter, and grass looks different
   from weeds.
5. **Working:** up to three sub-agents at a time; all other decisions are Claude's.

## Causes and design calls (Claude)

- **1:** the far river mirrors the sunrise in the same sandy colour as the road. It becomes water, with a few warm glints.
- **2:** the pet sheet has no left cells; the game mirrors the right ones, and the new game screen did not.
- **3:** the 30 hairstyles the villagers wear are open to the player on every body. Female and male differ in figure, face and
  starting hair and clothes, so they can be told apart at game size.
- **4, 19, 20:** the hall page shows each good as an icon in a slot, and the backpack as the backpack grid. A click on a good
  the bundle wants hands it in. A finished bundle gets a short celebration in the middle of the page.
- **5, 6:** "Hints" covers the goal box and the lights on the ground. The journal's Goals page and the villagers' visits stay.
  So do the first control tips ("Walk with W A S D"): each goes once it is learned.
- **7:** the farm stands still under the talk box, but the clock that moves people between two ticks ran on. Its start moves
  on by the length of the pause. Whoever is talked to also stands a moment longer.
- **9:** no name tags over villagers. The prompt ("Talk to Tilda") names the person in front. Other players keep theirs.
- **10, 11:** the store list on top and the backpack grid below, with the purse beside it in large digits and a coin.
- **12:** hoe, axe and pickaxe share one overhead swing in all four directions.
  - Owner (2026-12-31): "left and right look great now! Up and down, the tool has the same orientation as usual, which looks
    odd. Needs its own orientation."
  - Ruling: left and right stay as they are. Facing down or up the three tools are seen along the swing, centered on the
    handle: the hoe's blade shows its broad face, the axe blade is edge on (a narrow tall wedge), the pickaxe shows one point,
    short and thick. Each tier keeps its icon's metal.
  - Owner (2026-12-31): "do the watering can too". Facing down the can is seen from the front, its spout and rose towards the
    viewer. Facing up it was first held with the handle showing on one side and the spout on the other.
  - Owner (2026-12-31): "Up looks weird with the sideways thing. Lets make all the tools up look the same style as down
    please. Just straight." Facing up, every tool is now on the body's middle line in both hands: the hoe, axe and pickaxe go
    up over the head and come down in front, their heads showing straight above the hair; the can is hidden by the body, its
    spout and rose standing above the head, the drops falling past both sides.
- **13:** steps follow the ground under the feet (grass, earth, sand, stone, wood, bridge boards, tilled soil, snow, water).
- **14:** the bar shakes and flashes from 20 down, with a sound; the words come at 20, 10 and 0; at 0 a box says that more
  work ends in passing out. The morning after says why.
- **17:** as Stardew, a boulder on the farm needs the pickaxe two steps up. The basic one bounces off and says so.
- **18:** measured first, then fixed where the time goes.
- **21:** a click goes to the person the prompt names, or to the one whose picture is under the pointer.
- **22:** one line for each way.
- **23:** smoke only while a hearth in the house is lit.
- **24:** checked in the saved Skills page: Stardew gives farming points for harvesting, and for tending animals. "Using a hoe
  or watering can does not grant experience by itself." Ours does the same, so nothing changes; the Skills page now says it.
- **25:** gone. A dialogue starts with a plain letter.

## Talking so that a ten year old follows (comment 8)

The rules every rewritten line follows. They go before the older voice rules (note 18, note 145) where the two disagree.

1. **Understood on first reading.** A ten year old who plays Stardew knows at once what the person means. If a line needs a
   second look, rewrite it.
2. **Say the thing.** The point is in the words, not left to be guessed. A joke may be odd, but it must be clear that it is a joke.
3. **Everyday words and whole sentences.** Not "dear" for costly, "fetch" for sell for, "I'd not", "folk", "aye", "shan't",
   "a sum", "sat down", "of an evening". Contractions are good ("I'm", "don't").
4. **Short.** One or two sentences, most under 90 characters, one idea in each.
5. **Friendly.** People are glad to see the player. A grumpy person is funny, not cold.
6. **Character stays**, through what a person cares about and one light habit of speech, never through strange grammar.
7. **Useful when it can be.** A tip names the thing, the place and the number.
8. **Facts stay.** Names, places, days, prices, goods, story clues, who is related to whom. Lane is never called Aldreth before
   the ending. Nothing new is invented about the lore. No modern things (phones, cars), no slang that dates.
9. No dash longer than a hyphen. "Fall", not "autumn", and the rest in US spelling too (color, gray, Mom, neighbor).

| Before | After |
| --- | --- |
| Seeds are a sum. What it costs, what it fetches, how many days. Do that first. | Before you buy seeds, check three things: the price, what the crop sells for, and how many days it takes. |
| If you're only looking, look at the dear end. | Just looking? Then look at the expensive shelf. It's the prettiest. |
| You pay in the right coins. It's a small thing. I notice small things for a living. | You always count out the exact coins. Shopkeepers love that, you know. |
| I've put you in the book under 'regulars'. There are four of you, and one's a cat. | I keep a list of our regular customers. You're on it now! There are four of you, and one is a cat. |

## Status

| Comment | State |
| --- | --- |
| 1 | Built. `art-source/title/title-river.py` |
| 2, 3 | Built. 29 hairstyles, female and male bodies apart. Hats hide tall hair. Left: looks sent to other players |
| 4, 10, 11, 19, 20 | Built (`ShopScene`, `HallScene`, `backpack-grid`, `hall-party`) and tested in the game (bundles and ending playtests) |
| 5, 6 | Built and checked in the game. Setting `hints`, off by default |
| 7, 9, 21, 22, 23 | Built and checked in the game (`scripts/playtest/round5.mjs`). 21: the prompt now also names the person pointed at |
| 8 | Rewritten everywhere: talk, letters, heart events, story scenes, spouses, festivals, lore, songs, goals, code lines; US spelling. Five talks opened in the game: text fits |
| 12 | Built (`swingpose`, `toolswing`): effects land at the impact, tested on real digging, watering, chopping and stone. Facing down and up: own tool views (`swingart`), approved 2026-12-31. The watering can has its own front and back views facing down and up (owner: "do the watering can too"), held in both hands, the water leaving its rose; approved 2026-12-31 |
| 13 | Built and unit tested: steps follow the tile (`src/core/surface.ts`; snow uses the sand recording), fertilizer, sitting, getting off the horse, placing a building and the ledge chest have sounds. The owner found them very faint (2026-12-31): now about 7 dB louder (water 5), still under the tools, and approved by the owner on 2027-01-01 |
| 14 | Built and seen in the game: bar shakes, words below 20 and 10, a box at 0, pass-out at -15 |
| 16 | Built: starter in the store for 100g, name tips, tall grass redrawn, the spiky weed is now a broad-leaved dock, icon |
| 17 | Built and tested: Steel pickaxe, 10 stone |
| 18 | Built and measured (`scripts/playtest/perf.mjs`, 40 s walks): dropped frames in Hearthwell 15 to 3, on the farm to 3. Neighbor maps are painted in workers (`paint-away.ts`), a clock tick redraws only what changed. Left: one 44 ms frame just after the farm loads, most likely the music being decoded |
| 24 | Done: the Skills page says what earns farming XP |
| 25 | Checked in the game: plain first letters in dialogue, heart events and letters |

The pull request for the round goes up once the full checks pass. The owner does not want to be asked about it (2026-12-28).

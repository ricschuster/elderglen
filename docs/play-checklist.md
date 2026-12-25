# Playing ring 1 by hand: a checklist

For the owner (#951). In the order a player meets things. Single player only. The record of what was checked, and when,
stays in `docs/handoffs/PLAYCHECKS.md`.

- **To jump:** `npm run dev`, then the backtick key (the DBG button on a tablet), Stages, a group, Go. A stage is a new game
  in save slot 5, so do not keep a real save there. A stage's id is in `code` at the end of a line.
- **`[name]`** means that `scripts/playtest/name.mjs` checks that it works. There, look only at feel, pace, looks and sound.
- **`[-]`** means that no script plays it. Check that it works as well.

## 1. First days (`new-game`)

- Start a new game and play to the first night. Expect to know what to do without being told. `[play]`
- Till, plant, water, sleep. Expect each swing to feel quick and to sound right. `[play]` `[audio]`
- Ship a crop in the bin and sleep. Expect the summary, then the money. `[bin]`
- Stay out until 2 am. Expect to pass out and to wake in bed. `[late]`
- Talk to five people in Hearthwell. Expect five voices that you could tell apart. `[-]`
- On a tablet only: open a chest and hold a finger on an item in it. Expect a box that names the item. Then drag the list up
  and down. Expect it to follow your finger. `[-]`

## 2. Saves and controls (`new-game`, `late-game-100`)

- Quit in the middle of a day and Continue. Expect the same day. `[save]`
- Choose Restart this day. Expect the morning, beside your bed. `[save]` `[restart-day]`
- Export the save and import it in another slot. Expect the same farm. `[save]`
- On the tablet, sleep one night at day 100. Expect no long wait. `late-game-100` `[-]`
- On the tablet, try all nine control schemes in Options for a minute each, with a tool and with a weapon. Expect to like at
  least one. `[tap]` and `[touch]` play a part of them. Compare with Stardew if you can (SC-188 is the one check still open).
- On the desktop, walk with the keys and use tools with the mouse for ten minutes, then play with keys alone. Expect no
  wrong tile. `[mouse]` `[controls]`

## 3. Fishing and ponds

- Fish with the first rod, then the best one. Expect the bar to feel easier. `fishing-reed-pole`, `fishing-hearthwell-rod` `[rods]`
- Stock the pond, then try a second kind of fish. Expect a refusal in plain words. `farm-pond-stocked` `[pond]`
- Take the roe, and fill the pond's request. Expect room for more fish. `farm-pond-product`, `farm-pond-quest` `[pond]`
- Order a pond from the carpenter. Expect the placing to be clear. `farm-pond-to-order` `[pond]`

## 4. The mines (`mines-30`, `mines-60`, `mines-100`, `mines-120`)

- Fight for five minutes on each floor. Expect fair hits, and creatures that you can run from. `[combat]` `[mine-floors]`
- Break rocks with each of the three bombs. Expect a bigger ring each time, and to be hurt if you stand in it. The bombs are in
  the pack in `farm-tapper-tea-bombs`; go in by the mine door. `[-]`
- Pull the lever on floor 120 and sleep. Expect a dangerous mine the next day. `mines-120` `[wall-lever]`

## 5. Farm things (`farm-tapper-tea-bombs`, `farm-night-lights`)

- Sleep one night, then pick the tea bush by the house and plant the sapling. Expect one leaf and a small bush. `[-]`
- Put a tapper on an oak and one on a pine. Expect to see which is which, and pine tar after five nights. `[-]`
- Walk round the farm at 10 pm. Expect warm pools of light, and to find your door. `farm-night-lights` `[-]`
- Light the second campfire by hand. Expect its light to come at once. `farm-night-lights` `[-]`
- Build a coop and a barn from the debug menu (Farm buildings) and buy animals. Expect them to walk out in the first hour,
  and to block you but never trap you. `[farmstead]` `[animals-block]`

## 6. The village hall (`hall-1` to `hall-6`)

- Hand in one bundle by hand (goods from the debug menu, Items). Expect it to feel like a gift, not like a form. `day-28-first-bundle` `[bundles]`
- Finish a room. Expect a story scene and a room that looks lived in. `[hall-scenes]` Watch all six:
  `hall-scene-foragers-shelf`, `-larder`, `-water-room`, `-hearth`, `-guests-board`, `-last-seat`
- Stand at the doorstop after each scene. Expect a new line. `[hall-scenes]`
- Read the herb stall in the hall. Expect three to five goods. `hall-1` `[systems]`
- Ride the cart to each stop. Expect to step off in the right place. `hall-6` `[systems]`
- Choose a hat, and take it off again. Expect it to sit well from all four sides. `hall-6` `[systems]`

## 7. Hearts and gifts

- Walk about in the hat shop. Expect Cordelia's first scene to start by itself. `heart-event-first` `[sweep]`
- Watch a scene at 8 hearts. Expect to care, and then to know from its name and tip what the gift is. `heart-gift-8` `[sweep]`
- Watch a scene at 10 hearts and wear the ribbon. Expect the name to make sense in the hat box. `heart-gift-10` `[sweep]`
- Pick three people that you like and see all five scenes of each, one a day. Expect people to move, and no wrong "he" or
  "she". `hearts-everyone-10` `[sweep]` `[heart-extras]`
- Replay one from the Social tab. Expect the same scene and no second gift. `[heart-extras]`
- See Cordelia's 4 heart scene, then sew something at her machine and dye it. Expect a shirt you can wear. `tailoring` `[systems]`

## 8. Found pages, songs and the stew

- Dig the digging spots for a few days. Expect a library page now and then. `new-game` `[lore]`
- Read all twenty pages at the library shelf. Expect some to disagree, and to enjoy settling it. `lore-all-pages` `[lore]`
- Read the carved stones that you pass. Expect to notice them. `[lore]`
- Give Dunmar a gem (debug menu, Items). Expect it on the gallery shelf, where you put it. `lore-all-pages` `[-]`
- Talk to Hattie and to Walter at the inn on Friday, then stay until 8 pm. Expect a verse, a tale, and the whole room
  singing. `songs-friday-inn` `[songs]`
- Hear a song to its end. Expect it to be neither too long nor too quiet. `songs-friday-inn` `[songs]`
- Ask Rosmarin about the dish, hear the four parts in the village, cook the stew at home, bring it back, buy the beach ring.
  Expect to follow it without notes. The parts are in the pack. `stew-ready` `[stew]`

## 9. Festivals (each stage is the day before: sleep, then walk there)

- Hat Parade `hat-parade-eve`, Seedswap Fair `seedswap-fair-eve`, Cake Day `cake-day-eve`, Lamplight Evening
  `lamplight-evening-eve`, Harvest Showing `harvest-showing-eve`, Midwinter Feast `midwinter-feast-eve`. For each: walk in when it
  opens, talk to all, do the main thing, leave. Expect a crowd, one good moment, and an easy way out. `[sweep]`
- Frostday: win or lose the ice fishing. Expect a fair contest. `frostday-eve` `[sweep]`
- Hollow Eve: find the chest in the small maze, then in the large one of year 2. Expect to get lost, but not cross.
  `hollow-eve-eve-odd`, `hollow-eve-eve-even` `[sweep]`
- Night Market: visit all three evenings, and fish from the pier. Expect a reason to come back each night.
  `night-market-evening-1`, `-2`, `-3` `[sweep]`

## 10. Other places

- Walk to every place on foot once: Forest, delta, beach, Mountain, quarry, cove. Expect no wall that you cannot see. `season-summer`
  `[forest]` `[delta]` `[mountain]` `[quarry]` `[cove]`
- Walk round the Secret Woods with a weapon. Expect creatures that are a threat, not a pest. `trail-note-1` `[secret-woods]`
- Visit the farmstead and the fisher's hut. Expect rooms that belong to somebody. `forest-farmstead`, `fisher-hut` `[farmstead]`

## 11. Marriage

- Buy the token from the rain peddler (debug menu, Weather: rain) and propose. Expect a yes that feels earned. `courting` `[marriage]`
- Sleep to the wedding. Expect guests who say something of their own. `engaged` `[marriage]`
- Live three days with a spouse. Expect breakfast talk, a day of their own, and a way home. `married` `[spouse-day]`
- Say yes to a child, about a week after the wedding. Expect one in the nursery, who plays and is not in the way. `married`, `married-two-children` `[family]`
- File a divorce at the hall ledger, take it back, then file again and sleep. Expect sadness, not a joke. `married` `[marriage]`
- Court the same person again. Expect that it can be mended. `married`, after the line above `[family]`

## 12. The end of ring 1

- Hand in the last good. Expect the Last Seat scene, and no end screen. `ending-one-left` `[ending]`
- Walk into the village on the next sunny day. Expect everyone, the song, and the mended bridge. `bridge-scene` `[ending]`
- Cross the bridge. Expect to want to go on, and to understand that you cannot yet. `bridge-scene` `[ending]`
- Be on the farm the next morning. Expect a visitor. `stage-3-visit` `[ending]`
- Follow the four notes. Expect to find each place from the words alone. `trail-note-1`, then `trail-fish`, `trail-jar`,
  `trail-crop`, `trail-done` `[ending]`
- Sleep to the shrine's visit in year 3. Expect a kind reckoning. `shrine-year-three` `[shrine]`

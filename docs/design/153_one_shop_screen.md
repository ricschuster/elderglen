# 153 One shop screen

Status: settled 2026-12-29 (owner rulings below); see "Built" at the end for how far it is.

The owner, 2026-12-29: "for places that have a shop component to them, lets make the UI very similar and use the store as a
reference, which is modelled after Stardew", with a picture of the Stardew store.

## Owner rulings (2026-12-29)

1. **One layout (Stardew):** every place that sells something has the general store's screen (`ShopScene`, note 150).
2. **The keeper (Stardew):** every shop, the store included, shows the keeper's portrait and a short greeting at the left of
   the goods.
3. **Counters that do more than sell (Stardew, from memory):** they ask first what the player wants, and then open a screen
   with only that. The smithy asks Shop, Upgrade tools or Crack geodes; the carpenter asks goods or building work.

## The screen

| Part | Rule |
| --- | --- |
| Left | The keeper's portrait in its frame, the name under it, and the greeting in a box below |
| Top right | The goods, four rows in view: picture, name, how many the player has, price with the coin. A click on a row buys one, the x5 button five. What cannot be afforded is faded and says how much is short |
| Middle | One or two lines on what the picked thing is or does |
| Bottom | The whole backpack as a grid, faded where this shop does not buy the thing, and the purse beside it. A click on a slot sells, as in the store |
| Keys and touch | As in the store today |

- **A price that is more than coin** (bars, wood, goods) shows each part as a small picture with its number, before the coin.
- **A row that is a service** (an upgrade, a geode, a building) is worked like a good: a click on the row does it. What cannot
  be done now is faded and says why.
- **What each shop buys** does not change. A shop that buys nothing still shows the backpack, all faded, so that the player
  sees what they carry.
- **A stall without a named keeper** shows its own picture or sign in the portrait frame, never an empty box.
- **Greetings:** one or two lines a keeper, in their voice (note 09 and the cast notes), a few to choose from by day.
  Written by us; nothing of Stardew's text.
- **No rule changes:** stock, prices, opening hours and what a guest may do stay as they are.

## Where it goes

| Package | Screens |
| --- | --- |
| S1 | The shared screen; the general store with all its special counters (`ShopScene`); the smithy (`SmithyScene`) with its question |
| S2 | The forge hut (`SmithScene`), the trainer, the animal keeper (`KeeperScene`), the backpack offer |
| S3 | The carpenter's goods and building work (`CarpenterScene`), the Night Market and festival counters, the ring shop |

Not shops, so not changed: the shipping bin, crafting, cooking, the hall, the gallery, the tailor and the free catalogue.

## Built

**S1 (2026-12-29):** the shared screen, the general store with its ten special counters, and the smithy.

- **The shared screen** is `CounterScene` in `src/scenes/CounterScene.ts`. A counter is a scene that extends it and calls
  `openCounter({ title, keeper, rows, buys })` once, from `create` or after a question. It owns the layout, keys, touch,
  the hall mark and warning, the `shopWord` line and guest following.
- **Rows** (`CounterRow`) are data: name, item or icon, `have`, `coin`, `goods` (each with its picture), `why`, `five`, `about`
  and `run`. What a price lacks ("5 gold bars, 7900g short") is worked out by the screen, so `why` is only for other reasons.
  A faded row still runs, so the rules can refuse it in words.
- **What it buys** (`CounterBuys`) is `takes`, `unit` and `sell`. Without it the whole backpack is faded.
- **Keepers and greetings** are in `src/content/shop-keepers.json`, read by `src/core/shopkeepers.ts`. A greeting changes
  by the day. A named keeper's portrait always shows. The plate says their name once the player has talked to them or been
  served by them, and the trade until then. A stall without a named keeper shows its own picture and the trade.
  (Changed 2026-12-30: an unmet keeper showed a good's picture, against ruling 2.)
- **The question** is `ask` in `src/scenes/ask.ts`: the dialogue box with the keeper, a line and up to six answers. The last
  answer is the way out, and Esc picks it. The smithy asks Shop, Upgrade tools, Crack geodes or Leave. A finished tool is
  said in the question, and collecting it is the first answer.
- **Raw ore** is sold at the smithy from the backpack grid, not by rows of its own. The price is as before. The hall's
  warning now guards it too.
- **The check:** `node scripts/playtest/shop-one.mjs` (mouse and touch). `STILL=1` before any playtest keeps an edit
  elsewhere from reloading the page.

**S2 (2026-12-29):** the forge hut, the trainer, the animal keeper and the backpack offer.

- **The forge hut** (`SmithScene`) asks first: Show her a copper ore (only until it is handed over, first in the list,
  faded without one), Ore and coal, Weapons, boots and bombs, Work on rings (only with rings to work) and Leave. Raw ore is
  sold from the backpack on each of its screens. The old `oreRows` is gone, and with it the unused elixir rows.
- **The trainer** (`TrainerScene`) sells and does nothing apart from that, so one screen with no question: the free
  weapons, what she keeps, the rings and the lost things are rows. Her opening words are said on the first visit.
- **The animal keeper** (`KeeperScene`) asks Hay and goods, Young animals or Leave. A picked animal turns the list into
  Buy it, Name it and Back; Esc and Close leave that offer before they leave the screen.
- **The backpack offer** (`PackOfferScene`) is one offer, so it is the question box with the store keeper, not the screen.
- **Small additions:** `CounterRow.note` (words in place of a price), `CounterScene.firstRow`, and `faded` on an answer.
- **The check:** `STILL=1 node scripts/playtest/shop-two.mjs`.

**S3 (2026-12-29):** the carpenter, the four Night Market stalls, the six festival counters and the ring shop.

- **The carpenter** asks Buy goods, Building work, Renovations or Leave. A price in wood, stone or bars shows in parts, work
  under way says in how many days it is ready, and while the house is being worked on the goods are faded.
- **The stalls** show their own picture and a nameless seller; the road trader has the hot drink as the first row. A shut
  stall shows its goods faded.
- **A festival counter** is `FairScene` (`fair`), opened by `FestivalScene`. None has a named keeper, so each shows its
  stall. The Harvest Showing prices some lines in show tokens (`CounterRow.tokens`) and counts them under the purse
  (`CounterView.purseNote`).
- **The ring shop** has the full screen, not the question box: it sells a thing for coin and three goods, so the price in
  parts and the backpack beside it are of use.
- **A refusal** is cut to a few words beside the price, and the whole of it goes to the line under the goods
  (`rowWhy` in `shopkeepers.ts`).
- **The check:** `STILL=1 node scripts/playtest/shop-three.mjs` (mouse, then touch).

**For S2 and S3:** add an entry to `shop-keepers.json`, extend `CounterScene`, send deals with `this.act(intent, line)`, and use
`ask` where the counter does more than sell (the carpenter). A screen that opens another one (building placement)
does that from its row's `run`.

**Left:** the owner's look at S1, S2 and S3.

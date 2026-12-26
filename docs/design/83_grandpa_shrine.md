# 83 The ancestors' shrine and the evaluation (draft)

Status: draft, 2026-11-11. The four forks below were decided with the owner.
The point list is the assistant's proposal for the owner to reshape, and every
number is a placeholder. The shrine and evaluation scene are built to shell level (see "Built status"). Stardew's Grandpa page was read
as reference only (ADR 0002, saved page, checked in note 54 as SC-132). No text
is copied.

## Stardew, for comparison

21 points; candles at 0 to 3, 4 to 7, 8 to 11 and 12 or more. The statue needs
all four. Nothing else changes in the game.

## Decided with the owner (2026-11-11)

1. **There is a shrine with candles (Stardew), and it is an ancestors' shrine
   (owner, 2026-11-11).** Oriel Thimblemoss did not die (note 09, "The relative":
   they retired to Evenglade), so this is not a grave and Oriel is not a ghost.
   It honours the Thimblemoss line, "connecting to the past". It stands in a
   special place on the farm, not beside the path (the spot is open, below). It
   lights up to four candles.
2. **The evaluation runs at the start of year 3, and can be redone any time
   (Stardew).** A note at the shrine says so. Redo is by placing a Diamond in the
   shrine, as Stardew does. It only rewards. Year two loses nothing (note 63).
3. **The score counts our own milestones, about 20 points.** Not the museum,
   marriage, pet or keys, which we lack.
4. **The top candle gives a statue (Stardew), paying Hearthsilver ore.** Stardew's
   Statue of Perfection pays 2 to 8 iridium ore a day when you interact with it.
   Ours pays the metal above gold, Hearthsilver ore (note 22, note 44).

5. **Points and cuts follow Stardew's (owner, 2026-11-11).** 21 points (corrected
   2026-11-18, the rows add to 21), candles at
   1 to 3, 4 to 7, 8 to 11 and 12 or more.
6. **The statue pays 2 to 8 Hearthsilver ore, once a day, as Stardew (owner,
   2026-11-11).** Used by hand, not a machine. Hearthsilver nodes give 1 to 2 ore
   (note 22), so tune this if it floods the smith.
7. **A co-op farm has one score (owner, 2026-11-11).** Every player's work counts
   together, with one set of candles and one statue. Stardew's co-op behaviour is
   not checked.
8. **A wedding or festival delays the year 3 scene, the candles still light
   (Stardew, checked on the saved page).** Assistant's default, not asked.

9. **The evaluation is a quiet scene at the shrine, then a letter from Oriel
   (owner, 2026-11-11).** The candles light, a few short lines come from the
   ancestors, and the next morning a warm, brief letter from Oriel arrives by
   post. Oriel stays alive and far away. Stardew's Grandpa returns as a ghost
   (checked on the saved page); ours does not, as Oriel is alive.
10. **Three ancestors (owner, 2026-11-11):** a founder who first cleared the
    farm, a seedkeeper, and Oriel's own parent. Oriel is on a living marker, not
    carved. Names are open.
11. **The shrine is four candle stands around a standing stone (owner,
    2026-11-11),** one stand per candle, on a small stone circle, the family
    stone at the centre.
12. **Diamonds come from every Stardew source we already have (owner,
    2026-11-11):** gem nodes (mine from floor 50, Quarry, deep dig), plus rare
    monster drops (fishing treasure chests dropped as a source, owner 2026-11-18). Sources
    we lack (panning, Trout Derby, fish pond products) are added when built. Stardew's
    sources are in SC-134.

13. **Fish, shipped and cooking need every item on the list, one point each
    (Stardew, owner 2026-11-11).** The lists are the counters' own (note 39).
14. **Friends: 8 hearts with 5 villagers, then with 10 (Stardew, owner
    2026-11-11).** Our hearts are 250 points each (`friendship.json`), so 8
    hearts is 2000 points. Stardew tests for 1975, slightly under 8 hearts (saved
    page); ours tests for the full 2000. Children are excluded, as in note 39.
15. **The first evaluation is the long scene, a redo is short (owner,
    2026-11-11).** A redo only lights the candles and gives one line.
16. **The Diamond sells high and is liked by every villager as a gift (Stardew,
    owner 2026-11-11).** Stardew sells it for 750g and every giftable villager
    likes or loves it (saved Diamond page). The price is a placeholder for
    `07_tuning_numbers.md`.

17. **The shrine stands in the far north-west of the farm, under an old tree
    (owner, 2026-11-11).** Stardew's is also in the far north-west corner
    (saved page). The standing stone and four candle stands sit under the tree.
    The exact tiles are chosen in the farm layout (note 55, #776).
18. **Oriel's letter is warm and brief, a little dry, with a hint of Evenglade
    (owner, 2026-11-11).** Two short paragraphs: how Oriel is, a word on the
    candles, and one line about ring 2 that says no more. One letter, not one
    per candle count.
19. **Earnings and skill thresholds keep Stardew's numbers for now (owner,
    2026-11-11).** Tune in play, after the owner's hands-on M3 play, since note 07's
    income is still placeholder.

20. **"People who live forever" stays in Oriel's letter (owner, 2026-11-11).**
21. **The shrine's Diamond is a separate gem just below the Glimmerstone (owner,
    2026-11-11).** The Glimmerstone stays the top gem (note 22). The Diamond sells
    high and every villager likes it (decision 16).
22. **Diamond nodes start at floor 50, rarer above (Stardew, owner 2026-11-11).**
    A small share in the Cold Deeps (41 to 80, from floor 50) and a larger share in the Ember
    Deeps. "Rarer above 100" was the owner's wording for Stardew's pattern; the
    exact reading, and the rates, are open.
23. **Rates follow Stardew's (owner, 2026-11-11), now read from the saved pages
    (2026-11-17, SC-135).** The saved Mining, Quarry, Geodes and Diamond pages give:
    - A separate **Diamond node** rock, from floor 50, at 0.20 percent of rocks (1 in 500) in
      place of a stone, plus 0.0016 percent per floor after 50: 0.28 percent at floor 100,
      0.3104 percent at floor 119. In the Quarry about 0.55 percent of what spawns is a Diamond node.
    - A **monster drop** of 0.05 percent from any monster, only after the bottom of the mines
      (plus 0.1 percent per difficulty level in the hard modes).
    - **No geode source.** Geodes do not give Diamonds, so the 0.2 percent per geode
      placeholder is dropped.
    - Ordinary gem nodes give one of seven gems; the page gives no per gem odds (rate
      "very small", raised a little by mining level and luck).
    Ours: copy the three numbers above onto our floors (Diamond node 0.20 percent at floor
    50 rising by 0.0016 percent a floor, monster 0.05 percent after the Ember Deeps boss floor,
    no geode source). The Glimmerstone's 0.5 percent per gem node (note 22) is a different
    item and stays. **Built 2026-11-17** (decisions 16, 21 to 24, not the shrine): the Diamond item (`diamond`, sells 750, loved by every villager), the Diamond node rock (mine floor 50 on, Quarry spawn weight 0.5, about 0.55 percent), and the 0.05 percent monster drop once floor 120 is reached (there is no boss, note 22). Not on the gallery list (note 104's 95 stays). The old placeholder gem `gem-high-b` ("High gem B") was removed 2026-11-18.
24. **The Quarry gets a small gem node share, the deep dig a larger one (owner,
    2026-11-11).** Stardew lists both (saved Diamond page).

## The ancestors (owner picked Set A, 2026-11-11)

Hester Thimblemoss, the founder, who first cleared the farm. Fenwick
Thimblemoss, the seedkeeper, who kept the rare seeds. Bram Thimblemoss, Oriel's
parent. Oriel is on a living marker, not carved (decision 10).

## Draft lines (assistant's, placeholders for the owner to reshape)

No em dashes. `{name}` is the player. The scene is the long first one, then a
one-line redo. Line counts follow the evaluation, not the lines.

**The first scene (year 3, day 1).** The player is drawn to the old tree. The
four candle stands are dark. They light one at a time, as many as the score
earns, and the ancestors speak while they do.

- Hester: "I cleared this ground with a borrowed spade and a stubborn back.
  You have done more with it, {name}."
- Fenwick: "Seeds are a promise kept slowly. I see yours growing."
- Bram: "Oriel always said the farm would find the right hands. Look at them."
- Hester (after the last candle): "Tend it, and let it tend you."

If fewer than four candles light, a final line from Fenwick replaces Hester's:
"There is room on the stand yet. No hurry. The ground is patient."

**The redo (a Diamond placed, short).** The candles relight. One line, by the
count: "The light holds, {name}." with four candles; "There is more light to come."
with fewer.

**The statue.** At four candles the stone changes and can be used by hand
(2 to 8 Hearthsilver ore a day, decision 6). Its use line: "A gift, from the old
ground."

## Oriel's letter (draft, arrives by post the morning after the first scene)

Owner, 2026-11-11: likes the lines and the letter; keep it short, no extra paragraph.

> Dear {name},
>
> The valley tells me you have been busy, which is the polite way of saying it
> talks about you. I hear the candles are lit. Good. Hester would have pretended
> not to be pleased, and then told everyone.
>
> I am well and as comfortable as a person can be among people who live
> forever and are terribly patient about it. The seeds here keep odd hours and
> the tea is better than you would believe. You would be welcome at Evenglade,
> when the road suits you. Not before.
>
> With affection, and a little dust,
> Oriel

Notes: it names Evenglade once and says no more (decision 18). It does not
depend on the candle count. The wording on the longevity is a hint of the elves
and ring 2 (note 09) and is easy to cut if it says too much.

## Proposed points (about 20, placeholders)

| Area | Points | Source |
| --- | --- | --- |
| Earnings | 7 | One each at 50k, 100k, 200k, 300k, 500k; two at 1,000,000g |
| Skills | 2 | 30 total levels, then all at the top level |
| Fish | 1 | Every fish caught (fish counter) |
| Shipped | 1 | Every item shipped (shipped counter) |
| Cooking | 1 | Every dish cooked (cooking counter) |
| Friends | 2 | Eight hearts with five villagers, then ten |
| Hall | 3 | Every bundle done (1), the ending scene played (2) |
| Deepmark key | 1 | The floor 120 chest opened (note 22) |
| Slayer | 1 | The slayer goals done |
| Summit | 1 | The summit reached |
| Rare boost items | 1 | All found |
| **Total** | **20** | |

Candles: 1 at 0 to 3, 2 at 4 to 7, 3 at 8 to 11 and 4 at 12 or more (decided).
Several counters are locked at 0 until their systems exist, so four candles
cannot be reached yet.

## Open

1. Whether these lines read right: the voices, the "if fewer than four" line, and
   the redo lines. The owner reshapes them (the owner liked them on 2026-11-11).
2. The Diamond's name (placeholder), art and exact sell price (Stardew 750g), and
   its node, geode, Quarry and dig shares in `mine-bands.json` and
   `geodes.json`. Rates need the Stardew check (SC-135) or the placeholder stays.
3. What "rarer above 100" means in numbers: whether Ember Deeps nodes are more or
   less likely than the Cold Deeps, given that Hearthsilver digs from floor 100.
4. The shrine's exact tiles under the old tree, in the farm layout (note 55, #776).
5. The long first scene's exact length and shots (a scene runner like the heart
   events, #600), and the one-line redo.
6. Several counters are locked at 0 (slayer, elderfruit, friends), so four candles
   cannot be reached yet.

## Built status (2026-11-18)

Built: `src/core/shrine.ts` (score, candles, scene beats, redo, statue, Oriel's letter, save), `src/content/shrine.json`
(text, cuts, thresholds), `src/scenes/ShrineScene.ts` (first and redo modes), the farm hook (`FarmScene.shrineAction`
and `drawShrine`), the morning check in `sleep.ts` (`shrineCall`), the `ReportScene` launch, and stage
`shrine-year-three`. Tests: `tests/shrine.test.ts`. All lines are the draft text above.
The stone takes one Diamond for a redo (used up). At four candles the bare stone gives 2 to 8 Hearthsilver ore a day.

Confirmed by the owner 2026-11-18: point total 21 (rows kept, the note's "20" is wrong), 1 candle at 0 to 3,
trigger on the first free morning of year 3 after the report. Still to confirm: the rest below.

Diamond choices confirmed by the owner 2026-11-18: the 0.05 percent monster drop starts at floor 120, the bottom of the
Ember Deeps (no boss); a Crystalarium can copy the Diamond (Stardew); the old placeholder gem `gem-high-b` ("High gem B")
is removed from the game; there is no fishing treasure Diamond source (ours, on purpose; decision 12's mention of it is
dropped).

Placeholders, owner to confirm:

- **Tiles (Standard farm):** stone at x 7, y 5, with stands at (5,4), (9,4),
  (5,6) and (9,6), on the far north-west grass strip (rows 4 to 7), as `shrine` services in `farm.json`. No tree is drawn
  yet, only a shadow. On the Woodland farm the stone is at (6, 24)
  and the stands two tiles to each side, a row above and a row below (2026-12-25, note 147 F1).
- **Candle minimum:** the table says 1 candle at 0 to 3, decision 5 says 1 to 3. Built as 1 candle at 0 to 3.
- **Point total:** the table's rows add to 21, its total says 20. Built as the rows (21 reachable).
- **Friends:** counted from friendship hearts directly (8 hearts, non-children, 5 then 10), not the locked completion counter.
- **Rare boost items** is the elderfruit counter; **Hall** 1 is every bundle, 2 is the end screen seen (`endSeen`).
- **Trigger:** from the first morning of year 3 that is not a festival or wedding day, the scene is owed and plays after
  the morning report. Not played from "drawn to the tree" on the map.
- **Candle lighting:** one per spoken line (three lines, a fourth on the closing line at four candles), never more than earned.
- **Redo:** a Diamond is used up, any time (also before year 3, which leaves the first scene owed). Candles never go down.
- **Letter:** queued when the scene ends, arrives next morning. The player has no name, so `{name}` reads "farmer".
- **Statue:** used with Action on the stone, no Diamond held. Not a machine.

Real art, 2026-12-25 (note 146 G27): the pictures are `art-source/objects/shrine-*.png` (`shrine-seed.py`, exported by
`scripts/art/export_shrine.py`), drawn by `src/scenes/shrine-draw.ts` on the farm and in the scene. The stone shows a pinned note
until the first scene, then stands bare; at four candles its cuts turn silver and the day's ore lies on its foot until taken. Lit
candles flicker and light the night, radius 3 (placeholder).

Not built: a drawn tree on the farm, real voices, the fishing treasure Diamond source, co-op's shared score (M4).

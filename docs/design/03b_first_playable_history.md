# 03b First playable: scope and early lists (history)

Status: history, not a plan. Moved out of `03_milestones.md` on 2026-12-29. M2 closed on 2026-11-07, and most of the "M3
candidates" below are built since: the festivals, furniture and hats, tree types, marriage and the first festival games.

## First playable scope (draft, issue #12)

Decided in discussion on 2026-10-15. Still draft until played.

In:

- Day and energy cycle.
- Farming: plant, tend, harvest.
- Foraging: wild goods found near the farm.
- Skills for farming and foraging, leveled by doing.
- Two short seasons with different crops and foraging goods.
- Selling goods.
- A small version of centre 1 (village hall) with a few bundles.
- House upgrade: the first paid tier (`41_house.md`), added 2026-10-31. Tiers 2 and 3 and the cellar are M3.
- Rough placeholder art.

Out (non-goals for now, see the project brief): regions, ring 3, combat,
multiplayer (planned as M4, after M3), generated content, deep relationships, final name and polish.

### Centre 1 in the first playable

- **Size.** Four bundles (five until the Pantry was dropped, 2026-10-31), each asking for 3 to 6 items.
- **Requests.** Modelled on the original's approach, in our own names and
  items. A bundle names specific goods, and some bundles accept "any N of these
  M" so the player has choices. Some goods are tied to one of the two seasons,
  so what matters shifts over time and both foraging and farming are needed.
- **Starting set.** Season 1 foraging, season 2 foraging, season 1 crops,
  season 2 crops, and one mixed bundle that draws on all of them. Exact items
  wait for the crop and forage lists.
- **Hand-in.** The player hands items in one by one at the village hall. Each
  bundle remembers its progress between visits. The hall is always open.
- **Rewards.** Finishing a bundle gives a small reward (placeholder: seeds or a
  little money, to be tuned). Finishing all of them ends the first playable with a
  simple end screen.
- **Quality tiers, skill gates, tool upgrades.** Planned for M3, but quality
  tiers and tool upgrades were built early (#94, #97). Skill gates (recipe
  levels in `crafting.ts`) and professions (`professions.ts`) are built since.

### Done list

The first playable is done when all of these are true:

1. A day runs with energy and a clock, and the player can pass out and wake at
   home with a small cost.
2. The player can plant, tend and harvest crops, and forage wild goods.
3. Farming and foraging skills level up by doing.
4. Two short seasons run, each with its own crops and foraging goods.
5. The player can sell goods.
6. The village hall shows its bundles, accepts item hand-ins one by one, and
   keeps progress between visits.
7. Finishing a bundle gives its reward, and finishing all bundles shows an end
   screen.
8. The game can be saved and loaded between days.
9. It runs with rough placeholder art and no audio requirement.
10. The house can be upgraded once at the carpenter, opening the kitchen and
    double bedroom inside the same footprint (`41_house.md`). Tiers 2 and 3 and
    the cellar are M3.

A new idea during the build becomes an issue, not scope.

### Early M3 work

Built during M2 because it needed no design input and copies Stardew: quality
tiers, tool upgrades, eating, a weather forecast, a skills screen, a weekday
date, six more crops and three more forage goods. Numbers are in
`07_tuning_numbers.md`. This does not move the M3 scope, which is still fixed
by a design note before building.

### M3 candidates from reader feedback

Decided 2026-10-27 from reader 1's feedback. None are built. The M3
scope is in `13_m3_scope.md` (accepted, #130).

- Two festivals per season, one in M3 (`09_story_and_lore.md`): calendar #131, system
  #132.
- Bundle hints: a short hint per bundle, from a villager line or a tooltip.
  Part of the bundle format, #21.
- Customisation, first slice: house furniture and hats
  (`10_customisation.md`): #133. Furniture rewards are part of #21.
- Minigames, starting with a festival game (`11_minigames.md`): #134.
- The neglect rules and tone rules in `09_story_and_lore.md`: #135.
- The scope note that picks what is in and out of M3: #130.
- Tree types by region, as Stardew (`36_gathering_trees_sap_fiber.md`, SC-30):
  three types in fixed places outside the farm, regrowing when chopped, and some
  cosmetic ones that cannot be chopped. Decided 2026-11-06 for M3, not M2: #396.
- Marriage: moved into M3b on 2026-11-14 (owner), built from note 12 (#137, closed), slices 1 to 6 (#934 to #939) built to shell level on 2026-11-14.
  The ring 1 cast list (#136, note 20) and the final name (#138, Elderglen,
  ADR 0011) are settled and closed.

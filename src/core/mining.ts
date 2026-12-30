import type { Outcome } from "./actions";
import { findPage, pageRandom } from "./lore";
import { rngOf } from "./rng";
import { noteGathered } from "./quests";
import { dangerOre } from "./danger";
import { DIAMOND, gemDrop, gemShare, gemXp } from "./gems";
import { GEODE_SHARE, geodeDrop, geodeKindForFloor } from "./geodes";
import {
  COAL,
  COPPER_ORE,
  GOLD_ORE,
  HEARTHSILVER_ORE,
  IRON_ORE,
  QUARTZ,
  STONE,
} from "./ore";
import { bonusGeodeChance, coalFactor } from "./professions";
import { dropGoods } from "./ground";
import { COAL_SHARE } from "./mines";
import { swingCost } from "./upgrades";
import type { GameState } from "./save";
import { swingsToBreak, type RockKind, type Rocks } from "./rocks";
import { mealBonus, toolEnergy } from "./meals";

/** Energy for a pickaxe swing at tier 0 (note 22). The mining level saves some, as farming does for the hoe. */
export const PICKAXE_ENERGY = 2;

/** Mining XP for breaking a rock of each kind. Ours, placeholders ("a few XP, ore gives more"). */
export const ROCK_XP: Record<RockKind, number> = {
  stone: 2,
  hard: 3,
  copper: 5,
  coal: 4,
  quartz: 3,
  geode: 4,
  /** Gem nodes give by the gem dropped (`gemXp`); this is the floor. */
  gem: 8,
  /** The Diamond node gives the Diamond's own experience. */
  diamond: DIAMOND.xp,
  iron: 7,
  gold: 10,
  hearthsilver: 14,
};

/** A node gives 1 ore, and this chance plus a bit a level that it gives 2 or 3 (note 22, placeholder). */
export const EXTRA_ORE_BASE = 0.25;
export const EXTRA_ORE_PER_LEVEL = 0.03;
/** Prospectors get one more ore from a node this often. */
export const PROSPECTOR_CHANCE = 0.25;

/** Chance a broken hard rock gives coal instead of stone. Ours, a placeholder (note 07). */
export const HARD_COAL_CHANCE = 0.3;

/** The nodes that give ore, for dangerous mode's extra one. */
export const ORE_NODES: RockKind[] = ["copper", "iron", "gold", "hearthsilver"];

export interface Drop {
  id: string;
  count: number;
}

/** What a broken rock gives. Pure, given the rolls. */
export function drops(
  kind: RockKind,
  miningLevel: number,
  prospector: boolean,
  random: () => number,
  floor?: number,
  /** Coal's odds are multiplied by this (Coalseeker), capped at 1. */
  coalTimes = 1,
): Drop {
  if (kind === "stone") return { id: STONE, count: random() < 0.5 ? 1 : 2 };
  if (kind === "hard") {
    // Hard rock (note 78): stone, and now and then coal.
    if (random() < Math.min(1, HARD_COAL_CHANCE * coalTimes))
      return { id: COAL, count: 1 + (random() < 0.3 ? 1 : 0) };
    return { id: STONE, count: random() < 0.5 ? 1 : 2 };
  }
  if (kind === "geode") return { id: geodeDrop(floor, random), count: 1 };
  if (kind === "diamond") return { id: DIAMOND.id, count: 1 };
  if (kind === "gem") return { id: gemDrop(floor, random), count: 1 };
  if (kind === "quartz") return { id: QUARTZ, count: 1 };
  if (kind === "coal") return { id: COAL, count: 1 + (random() < 0.3 ? 1 : 0) };
  if (kind === "hearthsilver") {
    // Hearthsilver gives 1 to 2 ore a node (note 22); Prospector adds one.
    let n = random() < 0.5 ? 1 : 2;
    if (prospector && random() < PROSPECTOR_CHANCE) n += 1;
    return { id: HEARTHSILVER_ORE, count: n };
  }
  let count = 1;
  if (random() < EXTRA_ORE_BASE + EXTRA_ORE_PER_LEVEL * miningLevel)
    count = random() < 0.5 ? 2 : 3;
  if (prospector && random() < PROSPECTOR_CHANCE) count += 1;
  return {
    id: kind === "iron" ? IRON_ORE : kind === "gold" ? GOLD_ORE : COPPER_ORE,
    count,
  };
}

/** The pickaxe grade that breaks a boulder: Steel, and the stone it gives. Both as Stardew. */
export const BOULDER_TIER = 2;
export const BOULDER_STONE = 10;

const fail = (reason: string): Outcome => ({ ok: false, reason });

/** Ore from a node with the food effect on it: some nodes give one more. No roll without it. */
export function mealOre(
  g: GameState,
  count: number,
  random: () => number,
): number {
  const chance = mealBonus(g.meals, "ore", g.day.clock);
  return chance > 0 && random() < chance ? count + 1 : count;
}

/**
 * Swing the pickaxe at a rock. `floor` is the mine floor the player is on, or
 * undefined on the farm, where the rocks are `g.rocks`. A rock breaks after
 * its swings (`swingsToBreak`), gives its drop, and on a mine floor may
 * reveal the ladder. The drop lies on the ground
 * where the rock stood and walking over it pulls it in (note 22, settled
 * 2026-11-20): a full pack never stops a swing and nothing is lost.
 *
 * A `boulder` on the farm wants the Steel pickaxe, as in Stardew, and gives more stone (note 150).
 */
export function mine(
  g: GameState,
  x: number,
  y: number,
  floor: number | undefined,
  random: () => number = rngOf(g),
  boulder = false,
): Outcome {
  if (g.day.over) return fail("exhausted");
  const day = g.day.clock.day;
  const rocks: Rocks =
    floor === undefined ? g.rocks : g.mines.visit(floor, day).rocks;
  const rock = rocks.at(x, y);
  if (!rock) return fail("nothing to mine");
  if (boulder && g.toolTiers.pickaxe < BOULDER_TIER)
    return fail("needs a better pickaxe");
  const breaks = rock.hits + 1 >= swingsToBreak(rock.kind, g.toolTiers.pickaxe);
  const dug = !breaks
    ? undefined
    : boulder
      ? { id: STONE, count: BOULDER_STONE }
      : drops(
          rock.kind,
          g.skills.level("mining"),
          g.skills.has("prospector"),
          random,
          floor,
          coalFactor(g.skills),
        );
  // A node on a dangerous floor gives one more ore (note 22).
  const dangerous =
    floor !== undefined && g.mines.today(floor, day)?.dangerous === true;
  const drop =
    dug && ORE_NODES.includes(rock.kind)
      ? { ...dug, count: mealOre(g, dangerOre(dug.count, dangerous), random) }
      : dug;
  g.day.act(
    toolEnergy(
      g.meals,
      swingCost(PICKAXE_ENERGY, g.toolTiers.pickaxe, g.skills.level("mining")),
      g.day.clock,
    ),
    0,
  );
  if (!drop) {
    rock.hits += 1;
    return { ok: true };
  }
  rocks.remove(x, y);
  dropGoods(g, floor, x, y, drop.id, drop.count);
  noteGathered(g, drop.id, drop.count);
  // Rockhounds also turn up a geode in plain rock, as often as the nodes do (note 22);
  // a Geode Hunter turns up three times as many again (four times the base in all).
  if (
    floor !== undefined &&
    rock.kind === "stone" &&
    random() < bonusGeodeChance(g.skills, GEODE_SHARE)
  )
    dropGoods(g, floor, x, y, geodeKindForFloor(floor), 1);
  // And a gem as often as gem nodes turn up on that floor.
  if (
    floor !== undefined &&
    rock.kind === "stone" &&
    g.skills.has("rockhound") &&
    random() < gemShare(floor)
  )
    dropGoods(g, floor, x, y, gemDrop(floor, random), 1);
  // A Coalseeker also finds coal in plain rock, as often as the coal rocks turn up.
  if (
    floor !== undefined &&
    rock.kind === "stone" &&
    g.skills.has("coalseeker") &&
    random() < COAL_SHARE * (coalFactor(g.skills) - 1)
  )
    dropGoods(g, floor, x, y, COAL, 1);
  const ladder =
    floor !== undefined &&
    g.mines.rockBroken(
      floor,
      day,
      x,
      y,
      random,
      g.combat.noCreatures,
      mealBonus(g.meals, "luck", g.day.clock),
    );
  const level = g.skills.gain(
    "mining",
    rock.kind === "gem" ? gemXp(drop.id) : ROCK_XP[rock.kind],
  );
  const page =
    floor !== undefined
      ? findPage(g, "rock", pageRandom(g, "rock", x, y))
      : undefined;
  return {
    ok: true,
    item: drop.id,
    ...(page ? { page } : {}),
    ladder,
    levelUp: level ? { skill: "mining", level } : undefined,
  };
}

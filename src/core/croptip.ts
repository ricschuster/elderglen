import { roomTip } from "./animal-room";
import { CASK, caskStatus } from "./cask";
import { outdoorSoil } from "./blocking";
import { placedChestTip, type ItemTip } from "./itemtip";
import { cropById } from "./crops";
import type { Plot } from "./farm";
import { fertilizerById } from "./fertilizer";
import { potAt, potLook } from "./gardenpot";
import { fruitTreeById, isMature, MATURE_DAYS } from "./fruittrees";
import { itemById } from "./items";
import { statusText } from "./machines";
import type { FarmMap } from "./map";
import { storeOf } from "./mapstore";
import { isIndoorMachineMap } from "./placeables";
import { growthRate } from "./professions";
import type { GameState } from "./save";
import { daysToRipe, endingSeason, growingNights } from "./seedfacts";
import { tapStatus } from "./tapper";
import { isTeaMature, TEA_MATURE_DAYS } from "./teabush";

/** The tooltip of a thing standing in the world (note 148, "Reading the world"). */

export interface PlotContext {
  day: number;
  /** A greenhouse plot or pot: no season ends it. */
  indoors: boolean;
  /** The farmer's own growth speed (`growthRate`). */
  growth: number;
}

const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? "" : "s"}`;

/** The tip over a planted tile, undefined for bare soil. */
export function plotTip(plot: Plot, ctx: PlotContext): ItemTip | undefined {
  const crop = plot.crop;
  const def = crop && cropById(crop.id);
  if (!crop || !def) return undefined;
  const rate = ctx.growth + (fertilizerById(plot.fertilizer)?.growthBonus ?? 0);
  const left = daysToRipe(def.growDays - crop.daysGrown, rate);
  const again = def.regrowDays
    ? `Then every ${plural(daysToRipe(def.regrowDays, rate), "day")}.`
    : undefined;
  const lines: string[] = [];
  if (left === 0) {
    lines.push("Ready to pick.");
    if (again) lines.push(again);
  } else if (left > growingNights(def, ctx.day, ctx.indoors)) {
    const end = endingSeason(def, ctx.day);
    lines.push(
      crop.harvests > 0
        ? `Will not give more before ${end}.`
        : `Will not ripen before ${end}.`,
    );
  } else if (left === 1) {
    // The last growing picture looks nearly ripe, so say it is not.
    lines.push(
      plot.wateredToday
        ? "Not ripe yet. Ready tomorrow."
        : "Not ripe yet. Water it today to pick it tomorrow.",
    );
    if (again) lines.push(again);
  } else {
    lines.push(`Ready in ${plural(left, "day")}.`);
    if (again) lines.push(again);
    if (!plot.wateredToday) lines.push("Needs water today.");
  }
  return { name: def.name, kind: "Crop", text: lines.join("\n") };
}

function treeTip(
  g: GameState,
  map: FarmMap,
  x: number,
  y: number,
): ItemTip | undefined {
  const here = storeOf(g, map.indoors);
  const fruit = here.fruitTrees.at(x, y);
  if (fruit) {
    const def = fruitTreeById(fruit.id);
    const name = `${def?.name ?? fruit.id} tree`;
    const text = !isMature(fruit)
      ? `Fruit in ${plural(MATURE_DAYS - fruit.age, "day")}, with clear ground around it.`
      : fruit.fruit > 0
        ? `Ready to pick: ${fruit.fruit}.`
        : map.indoors
          ? "A new fruit every night."
          : `Bears fruit in ${def?.season}.`;
    return { name, kind: "Crop", text };
  }
  const bush = here.teaBushes.at(x, y);
  if (!bush) return undefined;
  return bushTip(bush);
}

function bushTip(bush: { age: number; leaves: number }): ItemTip {
  const text = !isTeaMature(bush)
    ? `Grown in ${plural(TEA_MATURE_DAYS - bush.age, "day")}.`
    : bush.leaves > 0
      ? "Ready to pick."
      : "Leaves in the last week of a season.";
  return { name: "Tea bush", kind: "Crop", text };
}

const nameOf = (id: string) => itemById(id)?.name ?? id;

/** What lies about on the farm and what clears it, so weeds and grass can be told apart (note 150). */
function groundTip(
  g: GameState,
  map: FarmMap,
  x: number,
  y: number,
): ItemTip | undefined {
  const tip = (name: string, text: string) => ({ name, kind: "Farm", text });
  if (g.weeds.at(x, y))
    return tip("Weeds", "Cut them with any tool. They often give fiber.");
  if (g.twigs.at(x, y)) return tip("Twig", "Chop it with the axe for wood.");
  if (g.rocks.at(x, y))
    return map.isBoulder(x, y)
      ? tip("Boulder", "Only a Steel pickaxe can break it.")
      : tip("Stone", "Break it with the pickaxe.");
  if (g.grass.at(x, y))
    return tip(
      "Grass",
      "Grows and spreads by itself. Cut it with the scythe: with a silo it becomes hay for animals.",
    );
  return undefined;
}

/**
 * The tip for what stands on a tile: a chest, a crop (in soil or a pot), a fruit
 * tree or tea bush, a machine, a cask or a tapped tree. Undefined for anything else.
 */
export function worldTip(
  g: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
): ItemTip | undefined {
  const thing = roomTip(g, map, mapId, x, y);
  if (thing) return { ...thing, kind: "Farm" };
  const chest = g.chests.get(mapId, x, y);
  if (chest) return placedChestTip(chest);
  if (isIndoorMachineMap(mapId)) {
    const m = g.indoorMachines.get(x, y, mapId);
    if (m)
      return {
        name: nameOf(m.id),
        kind: "Machine",
        text: statusText(g, x, y, mapId),
      };
  }
  if (g.casks.at(x, y, mapId))
    return {
      name: nameOf(CASK),
      kind: "Machine",
      text: caskStatus(g, x, y, mapId),
    };
  const soil = outdoorSoil(map) || (map.indoors && map.hasSoil);
  if (!soil) return undefined;
  const ctx: PlotContext = {
    day: g.day.clock.day,
    indoors: map.indoors,
    growth: growthRate(g.skills),
  };
  const pot = potAt(g, map, x, y);
  if (pot) {
    const look = potLook(pot);
    if (look?.kind === "tea") return bushTip(look);
    const plot = (pot.state as { plot?: Plot } | undefined)?.plot;
    return plot && plotTip(plot, ctx);
  }
  const plot = storeOf(g, map.indoors).soil.plotAt(x, y);
  if (plot?.crop) return plotTip(plot, ctx);
  const tree = treeTip(g, map, x, y);
  if (tree) return tree;
  if (map.indoors) return undefined;
  const machine = g.machines.at(x, y) ? g.machines.get(x, y) : undefined;
  if (machine)
    return {
      name: nameOf(machine.id),
      kind: "Machine",
      text: statusText(g, x, y),
    };
  if (g.trees.at(x, y)?.tap)
    return { name: "Tapped tree", kind: "Machine", text: tapStatus(g, x, y) };
  return groundTip(g, map, x, y);
}

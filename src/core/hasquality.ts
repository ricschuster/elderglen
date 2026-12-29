import { caskDays } from "./cask";
import { FISH } from "./fishing";
import { FROSTFIN } from "./icefishing";
import { allItems } from "./items";
import marketPier from "../content/market-pier.json";
import { SHELLFISH } from "./pots";
import { splitQuality } from "./quality";
import { TEA_LEAF } from "./teabush";

/** Groups of the item picker whose goods are harvested, picked or collected at a quality. */
const GROUPS = ["Crops", "Fruit", "Forage", "Animal goods"];
/** In those groups, but always normal: tea leaves and the fair's prize. */
const PLAIN = [TEA_LEAF, "blue-ribbon-melon"];

let ids: Set<string> | undefined;

/** Whether play can give this good a quality. Seeds, machines, dishes, stone and the like never have one. */
export function canHaveQuality(id: string): boolean {
  ids ??= new Set([
    ...allItems()
      .filter((i) => GROUPS.includes(i.group ?? "") && !PLAIN.includes(i.id))
      .map((i) => i.id),
    ...[...FISH, ...SHELLFISH, FROSTFIN, ...marketPier.fish].map((f) => f.id),
  ]);
  const { base } = splitQuality(id);
  return ids.has(base) || caskDays(base) !== undefined;
}

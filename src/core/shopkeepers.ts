// Who stands at a shop counter, how they greet, and what a row says when its price cannot be met
// (note 153). Free of Phaser and the DOM.
import data from "../content/shop-keepers.json";
import { servedBy } from "./goals";
import { itemWords } from "./itemwords";
import type { GameState } from "./save";
import { shownNameOf } from "./villagers";
import { hasFlag } from "./worldflags";

export interface CounterKeeper {
  /** Cast id; none for a stall whose keeper has no name. */
  villager?: string;
  /** What the plate says for a keeper who is nameless or not yet met. */
  label: string;
  /** The item whose picture stands in the frame then. */
  item: string;
  /** A picture that comes before the item's, with its square crop (x, y, size) in art pixels. */
  picture?: string;
  crop?: readonly number[];
  greetings: readonly string[];
}

export const COUNTER_KEEPERS: Readonly<Record<string, CounterKeeper>> =
  data.counters;

export type CounterId = keyof typeof data.counters;

/** True once the player knows who this is: they have talked, or been served over the counter. */
export const knowsKeeper = (g: GameState, villager: string): boolean =>
  g.friendship.met(villager) || hasFlag(g, servedBy(villager));

export interface KeeperShown {
  name: string;
  greeting: string;
  /** Whose portrait to show; none means the stall's own picture. */
  portrait?: string;
}

/** What the left of the shop screen shows today. A name the player has not learned stays unsaid. */
export function keeperShown(g: GameState, id: CounterId): KeeperShown {
  const k = COUNTER_KEEPERS[id]!;
  const greeting = k.greetings[g.day.clock.day % k.greetings.length] ?? "";
  if (!k.villager || !knowsKeeper(g, k.villager))
    return { name: k.label, greeting };
  return {
    name: shownNameOf(k.villager) ?? k.label,
    greeting,
    portrait: k.villager,
  };
}

/** The part of a price that is goods. */
export interface GoodsPrice {
  id: string;
  n: number;
}

/** "3 copper bars": bars are counted, wood, stone and the like are not. */
const amount = (id: string, n: number): string =>
  `${n} ${itemWords(id)}${n > 1 && id.endsWith("-bar") ? "s" : ""}`;

/** "3 copper bars, 500g short", or undefined when the player has it all. */
export function shortWords(
  g: Pick<GameState, "money" | "inventory">,
  coin = 0,
  goods: readonly GoodsPrice[] = [],
): string | undefined {
  const parts = goods.flatMap(({ id, n }) => {
    const missing = n - g.inventory.count(id);
    return missing > 0 ? [amount(id, missing)] : [];
  });
  if (coin > g.money) parts.push(`${coin - g.money}g`);
  return parts.length > 0 ? `${parts.join(", ")} short` : undefined;
}

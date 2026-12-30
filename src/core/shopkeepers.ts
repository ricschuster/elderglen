// Who stands at a shop counter, how they greet, and what a row says when its price cannot be met
// (note 153). Free of Phaser and the DOM.
import data from "../content/shop-keepers.json";
import { servedBy } from "./goals";
import { itemWords } from "./itemwords";
import type { GameState } from "./save";
import { shownNameOf } from "./villagers";
import { hasFlag } from "./worldflags";

export interface CounterKeeper {
  /** Cast id, whose portrait is shown; none for a stall whose keeper has no name. */
  villager?: string;
  /** What the plate says for a keeper who is nameless or not yet met. */
  label: string;
  /** A nameless stall's fallback for the frame, if it has no picture. */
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
  /** Whose portrait to show, met or not; none means the stall's own picture. */
  portrait?: string;
  /** True when `name` is the keeper's own, not the trade: the player has learned it. */
  named: boolean;
}

/** What the left of the shop screen shows today. A name the player has not learned stays unsaid. */
export function keeperShown(g: GameState, id: CounterId): KeeperShown {
  const k = COUNTER_KEEPERS[id]!;
  const greeting = k.greetings[g.day.clock.day % k.greetings.length] ?? "";
  const own =
    k.villager && knowsKeeper(g, k.villager)
      ? shownNameOf(k.villager)
      : undefined;
  return {
    name: own ?? k.label,
    greeting,
    portrait: k.villager,
    named: own !== undefined,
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

/** A refusal that only says the price cannot be met. */
const SHORTAGE = /^You need .*\bmore\b|do not have all/;

/** A refusal in the few words a row has room for; undefined leaves it to the price. */
export function briefWhy(problem: string | undefined): string | undefined {
  if (problem === undefined || SHORTAGE.test(problem)) return undefined;
  if (/busy|already (building|working|at work)/.test(problem))
    return "Busy now";
  if (/already (have|own|know)/.test(problem)) return "You have it";
  if (/Sold out/.test(problem)) return "Sold out";
  if (/pack is full/.test(problem)) return "Pack full";
  if (/first house upgrade/.test(problem)) return "After an upgrade";
  if (/closed|opens at|packed up|stands empty/.test(problem)) return "Closed";
  if (/Go to the festival/.test(problem)) return "Join first";
  return problem.length <= 24 ? problem.replace(/\.$/, "") : "Not now";
}

/**
 * What a row shows for a refusal: the few words beside the price, and the line under the goods.
 * What does not fit beside the price (a long shortage, a long reason) goes to the line.
 */
export function rowWhy(
  g: Pick<GameState, "money" | "inventory">,
  problem: string | undefined,
  about: string,
  coin = 0,
  goods: readonly GoodsPrice[] = [],
): { why?: string; about: string } {
  const short = shortWords(g, coin, goods);
  if (short && (problem === undefined || SHORTAGE.test(problem)))
    return short.length > 26
      ? { why: "Cannot pay yet", about: `${about} ${short}.` }
      : { about };
  const why = briefWhy(problem);
  if (why === undefined) return { about };
  return { why, about: why === "Not now" ? problem! : about };
}

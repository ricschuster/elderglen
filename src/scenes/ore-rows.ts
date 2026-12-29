import { itemById } from "../core/items";
import { ORES } from "../core/ore";
import type { GameState } from "../core/save";
import type { Intent } from "../core/protocol";
import { SMITH_STOCK } from "../core/smith";
import { buyPriceOn } from "../core/yeartwo";
import { iconKey } from "./art";
import type { Row } from "./panel";
import type { CounterBuys, CounterRow } from "./CounterScene";

/**
 * The ore and coal rows both smiths share: the smith dwarf at the Mountain
 * forge and the Hearthwell smithy (note 77, owner 2026-11-10) sell ore and
 * coal, never bars, and buy raw ore for coin. Same stock and prices at both.
 */
export function oreRows(
  g: GameState,
  act: (intent: Intent, done: string) => void,
): Row[] {
  const rows: Row[] = SMITH_STOCK.map((id) => {
    const def = itemById(id)!;
    const price = buyPriceOn(id, g.day.clock.day) ?? 0;
    const tryBuy = (n: number) => () =>
      act(
        { kind: "smith-buy", what: "ore", id, n },
        `Bought ${def.name}${n > 1 ? ` x${n}` : ""} for ${price * n}g.`,
      );
    return {
      label: def.name,
      icon: iconKey(id),
      detail: `${price}g  have ${g.inventory.count(id)}`,
      buttons: [
        { text: "Buy 1", run: tryBuy(1) },
        { text: "Buy 5", run: tryBuy(5) },
      ],
    };
  });
  for (const o of ORES) {
    const have = g.inventory.count(o.id);
    if (have < 1) continue;
    rows.push({
      label: `Sell ${o.name.toLowerCase()}`,
      icon: iconKey(o.id),
      detail: `${o.sellPrice}g  have ${have}`,
      buttons: [
        {
          text: "Sell 1",
          run: () =>
            act({ kind: "smith-sell", id: o.id }, `Sold for ${o.sellPrice}g.`),
        },
        {
          text: "Sell all",
          run: () =>
            act(
              { kind: "smith-sell", id: o.id, all: true },
              `Sold for ${o.sellPrice * have}g.`,
            ),
        },
      ],
    });
  }
  return rows;
}

/** The same ore and coal as goods on the shared shop screen (note 153). */
export function oreGoods(
  g: GameState,
  act: (intent: Intent, done: string) => void,
): CounterRow[] {
  return SMITH_STOCK.map((id) => {
    const price = buyPriceOn(id, g.day.clock.day) ?? 0;
    const name = itemById(id)!.name;
    return {
      name,
      item: id,
      have: g.inventory.count(id),
      coin: price,
      five: true,
      run: (n) =>
        act(
          { kind: "smith-buy", what: "ore", id, n: n as 1 | 5 },
          `Bought ${name}${n > 1 ? ` x${n}` : ""} for ${price * n}g.`,
        ),
    };
  });
}

/** What both smiths buy: raw ore. All of it goes at once, from every slot. */
export function oreBuying(
  g: GameState,
  send: (intent: Intent) => string | undefined,
): CounterBuys {
  const priceOf = (id: string) => ORES.find((o) => o.id === id)?.sellPrice;
  return {
    takes: (id) => priceOf(id) !== undefined,
    unit: (id) => priceOf(id) ?? 0,
    count: (id) => g.inventory.count(id),
    sell: (id, n) => {
      const all = n > 1;
      const why = send({ kind: "smith-sell", id, ...(all ? { all } : {}) });
      if (why !== undefined) return why === "sent" ? why : { refused: why };
      return { earned: (priceOf(id) ?? 0) * n };
    },
  };
}
